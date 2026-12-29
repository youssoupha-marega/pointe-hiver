import { useMemo, useState } from "react";
import { Pastille } from "./Accueil";
import { Courbe } from "./Courbe";
import { dateCourte, dateLongue, degres, mw, mwExact, NOMS, useApi, type Evaluation, type JourPasse, type LigneJournal, type Niveau } from "./api";

const HIVERS = [2025, 2024, 2023, 2022, 2021];
const JOURNAL = "https://github.com/youssoupha-marega/pointe-hiver/commits/main/journal";

const niveau = (v: number, j: JourPasse): Niveau =>
  v > j.seuil_eleve ? "élevé" : v > j.seuil_moyen ? "moyen" : "faible";

export function Jeu({ jours }: { jours: JourPasse[] }) {
  const [rang, setRang] = useState(0);
  const [reponse, setReponse] = useState<Niveau | null>(null);
  const [score, setScore] = useState({ vous: 0, regle: 0, modele: 0, total: 0 });
  // Un tiers de journées de chaque niveau, dans un ordre mélangé.
  const tirage = useMemo(() => {
    const melange = [...jours].sort(() => Math.random() - 0.5);
    const par = (n: Niveau) => melange.filter((j) => j.niveau_reel === n);
    const [a, b, c] = [par("faible"), par("moyen"), par("élevé")];
    const taille = Math.min(a.length, b.length, c.length);
    return [...a.slice(0, taille), ...b.slice(0, taille), ...c.slice(0, taille)].sort(() => Math.random() - 0.5);
  }, [jours]);
  if (!tirage.length) return null;

  const j = tirage[rang % tirage.length];
  const regle = niveau(j.principale_mw, j);
  const modele = niveau(j.comparee_mw, j);
  function repondre(n: Niveau) {
    setReponse(n);
    setScore((s) => ({
      vous: s.vous + Number(n === j.niveau_reel),
      regle: s.regle + Number(regle === j.niveau_reel),
      modele: s.modele + Number(modele === j.niveau_reel),
      total: s.total + 1,
    }));
  }
  return (
    <section className="jeu">
      <h2>À vous de deviner</h2>
      <p className="phrase">
        {dateLongue(j.date)} {j.date.slice(0, 4)}. La veille, on annonçait <strong>{degres(j.temperature)}</strong> en
        moyenne. Quel a été le niveau de la demande ?
      </p>
      <div className="choix" role="group" aria-label="Votre réponse">
        {(["faible", "moyen", "élevé"] as Niveau[]).map((n) => (
          <button key={n} disabled={!!reponse} aria-pressed={reponse === n} onClick={() => repondre(n)}>{n}</button>
        ))}
      </div>
      {reponse && (
        <div className="verdict" aria-live="polite">
          <p>
            <strong>{reponse === j.niveau_reel ? "Bien vu." : "Raté."}</strong> Le vrai niveau : {j.niveau_reel}, avec {mw(j.reel_mw)}.
            {" "}La règle simple disait : {regle}. Le modèle complet : {modele}.
          </p>
          <button className="suite" onClick={() => { setReponse(null); setRang(rang + 1); }}>Journée suivante</button>
        </div>
      )}
      {score.total > 0 && <p className="note">Vous : {score.vous} sur {score.total}. Règle simple : {score.regle}. Modèle complet : {score.modele}.</p>}
    </section>
  );
}

function Bilan({ e }: { e: Evaluation }) {
  const tous = e.evaluation.tableau.filter((l) => l.horizon === 1 && l.hiver === "tous");
  const p = tous.find((l) => l.methode === e.principale)!;
  const c = tous.find((l) => l.methode === e.comparee)!;
  const final = e.controle_final[e.principale]["1"];
  return (
    <>
      <p>Sur quatre hivers, la règle simple puis le modèle complet :</p>
      <div className="chiffres">
        <div><b>{p.vus} et {c.vus} sur {p.jours_eleves}</b><span>jours élevés vus la veille</span></div>
        <div><b>{p.fausses_alertes} et {c.fausses_alertes}</b><span>jours annoncés élevés à tort</span></div>
        <div><b>{p.erreur_mw.toLocaleString("fr-CA")} et {mwExact(c.erreur_mw)}</b><span>d'écart moyen, sur des sommets de 22 000 à 42 000 MW</span></div>
      </div>
      <p>
        <strong>L'échec à connaître :</strong> en décembre 2025, un mois gardé de côté jusqu'à la fin,
        la {NOMS[e.principale].toLowerCase()} a vu {final.vus || "zéro"} des {final.jours_eleves} jours élevés.
        Le {NOMS[e.comparee].toLowerCase()} en a vu {e.controle_final[e.comparee]["1"].vus}.
      </p>
      <div className="defile">
        <table>
          <caption>Prévisions pour le lendemain, quatre hivers, {p.jours} jours</caption>
          <thead><tr><th>Méthode</th><th>Écart moyen</th><th>Jours élevés vus</th><th>Annoncés à tort</th></tr></thead>
          <tbody>
            {tous.map((l) => (
              <tr key={l.methode} className={[e.principale, e.comparee].includes(l.methode) ? "retenue" : ""}>
                <th scope="row">{NOMS[l.methode]}</th><td>{mwExact(l.erreur_mw)}</td><td>{l.vus} sur {l.jours_eleves}</td><td>{l.fausses_alertes}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="note">
        Le modèle complet se trompe moins en moyenne, mais il n'a gagné que deux hivers sur quatre. Les deux sont donc suivis
        en public cet hiver. <a href="/guide/protocole/">Lire la règle de décision</a>
      </p>
    </>
  );
}

function Journal() {
  const { donnees, erreur } = useApi<LigneJournal[]>("/api/journal");
  return (
    <section>
      <h2>Le journal public</h2>
      <p>
        Chaque matin d'hiver, les prévisions sont écrites avant la journée. La vraie demande est ajoutée ensuite.
        GitHub garde la date de chaque ajout. <a href={JOURNAL}>Vérifier les dates sur GitHub</a>
      </p>
      {erreur && <p className="avis">Le journal ne répond pas.</p>}
      {donnees && (
        <div className="defile haut">
          <table>
            <thead><tr><th>Journée</th><th>Écrite le</th><th>Méthode</th><th>Prévu</th><th>Réel</th></tr></thead>
            <tbody>
              {donnees.map((l) => (
                <tr key={l.date + l.horizon + l.methode}>
                  <th scope="row">{dateCourte(l.date)}</th>
                  <td>{new Date(l.emise_le).toLocaleString("fr-CA", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" })}</td>
                  <td>{NOMS[l.methode]}</td>
                  <td>{mw(l.max_mw)}</td>
                  <td>{l.reel_mw === null ? "à venir" : mw(l.reel_mw)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}

export function Preuves() {
  const [hiver, setHiver] = useState(2024);
  const [methode, setMethode] = useState<"principale" | "comparee">("principale");
  const evaluation = useApi<Evaluation>("/api/evaluation");
  const passe = useApi<JourPasse[]>(`/api/historique?hiver=${hiver}`);
  const jours = passe.donnees ?? [];
  const prevu = (j: JourPasse) => j[`${methode}_mw`];
  const pires = [...jours].sort((a, b) => Math.abs(prevu(b) - b.reel_mw) - Math.abs(prevu(a) - a.reel_mw)).slice(0, 3);
  return (
    <>
      <header className="entete">
        <h1>Peut-on s'y fier ?</h1>
        <p>Voici ce que l'outil aurait annoncé la veille, avec les vraies prévisions météo de l'époque.</p>
      </header>
      {evaluation.erreur && <p className="avis">Les résultats ne répondent pas.</p>}
      {evaluation.donnees && <Bilan e={evaluation.donnees} />}
      <section>
        <h2>Rejouer un hiver</h2>
        <div className="choix" role="group" aria-label="Hiver">
          {HIVERS.map((h) => (
            <button key={h} aria-pressed={h === hiver} onClick={() => setHiver(h)}>
              {h === 2025 ? "Déc. 2025" : `${h}-${h + 1}`}
            </button>
          ))}
        </div>
        <div className="choix" role="group" aria-label="Méthode">
          <button aria-pressed={methode === "principale"} onClick={() => setMethode("principale")}>Règle simple</button>
          <button aria-pressed={methode === "comparee"} onClick={() => setMethode("comparee")}>Modèle complet</button>
        </div>
        {passe.erreur && <p className="avis">L'historique ne répond pas.</p>}
        <Courbe points={jours.map((j) => ({ date: j.date, prevu: prevu(j), reel: j.reel_mw }))} seuil={jours[0]?.seuil_eleve ?? 0} />
        <h3>Les trois pires erreurs</h3>
        <ul className="pires">
          {pires.map((j) => (
            <li key={j.date}>
              <strong>{dateCourte(j.date)}</strong> : {mw(prevu(j))} prévus, {mw(j.reel_mw)} en réalité <Pastille niveau={j.niveau_reel} />
            </li>
          ))}
        </ul>
        <details>
          <summary>Voir les chiffres jour par jour</summary>
          <div className="defile haut">
            <table>
              <thead><tr><th>Journée</th><th>Météo annoncée</th><th>Prévu</th><th>Réel</th></tr></thead>
              <tbody>
                {jours.map((j) => (
                  <tr key={j.date}>
                    <th scope="row">{dateCourte(j.date)}</th><td>{degres(j.temperature)}</td><td>{mw(prevu(j))}</td><td>{mw(j.reel_mw)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      </section>
      <Jeu key={jours[0]?.date} jours={jours} />
      <Journal />
    </>
  );
}

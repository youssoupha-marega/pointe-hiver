import { useEffect, useState } from "react";
import { dateLongue, degres, mw, NOMS, useApi, type Estimation, type Niveau, type Prevision, type Previsions } from "./api";

export const SENS: Record<Niveau, string> = {
  faible: "Demande habituelle pour l'hiver.",
  moyen: "La demande pourrait être forte.",
  élevé: "La demande pourrait compter parmi les plus fortes de l'hiver.",
};

const CONSEILS: Record<Niveau, string> = {
  faible:
    "Rien à prévoir selon nos calculs. L'outil manque parfois des jours chargés : si vous recevez un avis d'Hydro-Québec, suivez-le.",
  moyen: "Si c'est facile, évitez 6 h à 10 h et 16 h à 20 h pour la lessive ou la recharge.",
  élevé:
    "Prévoyez lessive, lave-vaisselle et recharge hors de 6 h à 10 h et de 16 h à 20 h. Surveillez l'avis officiel, envoyé la veille.",
};

export function Pastille({ niveau }: { niveau: Niveau }) {
  const barres = { faible: 1, moyen: 2, élevé: 3 }[niveau];
  return (
    <span className={`pastille n${barres}`}>
      <svg viewBox="0 0 18 14" aria-hidden="true">
        {[1, 2, 3].map((b) => (
          <rect key={b} x={(b - 1) * 6.5} y={14 - b * 4.5} width="4.5" height={b * 4.5} rx="1" opacity={b <= barres ? 1 : 0.25} />
        ))}
      </svg>
      {niveau[0].toUpperCase() + niveau.slice(1)}
    </span>
  );
}

/** Place la prévision et sa fourchette par rapport aux deux limites. */
function Jauge({ e, seuils }: { e: Estimation; seuils: [number, number] }) {
  const [bas, haut] = [20000, 44000];
  const place = (v: number) => `${Math.min(100, Math.max(0, ((v - bas) / (haut - bas)) * 100))}%`;
  return (
    <div className="jauge" role="img" aria-label={`Entre ${mw(e.bas_mw)} et ${mw(e.haut_mw)}`}>
      <div className="marge" style={{ left: place(e.bas_mw), right: `calc(100% - ${place(e.haut_mw)})` }} />
      {seuils.map((s) => <i key={s} style={{ left: place(s) }} />)}
      <b style={{ left: place(e.max_mw) }} />
    </div>
  );
}

function Carte({ p, seuils }: { p: Prevision; seuils: [number, number] }) {
  const avis = [p.principale, p.comparee];
  const accord = p.principale.niveau === p.comparee.niveau;
  const niveau = p.principale.niveau;
  return (
    <article className="carte">
      <p className="quand">{p.horizon === 1 ? "Demain" : "Après-demain"}</p>
      <h2>{dateLongue(p.date)}</h2>
      {accord ? (
        <>
          <Pastille niveau={niveau} />
          <p className="sens">{SENS[niveau]}</p>
          <p>{CONSEILS[niveau]}</p>
        </>
      ) : (
        <>
          <p className="sens">Avis partagés</p>
          <p>Nos deux méthodes ne voient pas le même niveau. Surveillez l'avis officiel.</p>
        </>
      )}
      <p className="detail">{p.raison}.</p>
      {avis.map((e) => (
        <div key={e.methode} className="avis-methode">
          <p><span>{NOMS[e.methode]}</span><strong>{mw(e.max_mw)}</strong>{!accord && <Pastille niveau={e.niveau} />}</p>
          <Jauge e={e} seuils={seuils} />
        </div>
      ))}
    </article>
  );
}

function Simulateur() {
  const [temperature, setTemperature] = useState(-20);
  const [finDeSemaine, setFinDeSemaine] = useState(false);
  const [demande, setDemande] = useState({ temperature, finDeSemaine });
  useEffect(() => {
    const attente = setTimeout(() => setDemande({ temperature, finDeSemaine }), 120);
    return () => clearTimeout(attente);
  }, [temperature, finDeSemaine]);
  const { donnees, erreur } = useApi<Estimation>(
    `/api/simuler?temperature=${demande.temperature}&fin_de_semaine=${demande.finDeSemaine}`,
  );
  return (
    <section className="simulateur">
      <div>
        <p className="etiquette">Simulation</p>
        <h2>Et s'il faisait {degres(temperature)} ?</h2>
        <label>
          Température moyenne de la journée
          <input type="range" min={-30} max={10} value={temperature} onChange={(e) => setTemperature(+e.target.value)} />
        </label>
        <div className="choix" role="group" aria-label="Type de journée">
          <button aria-pressed={!finDeSemaine} onClick={() => setFinDeSemaine(false)}>Jour de semaine</button>
          <button aria-pressed={finDeSemaine} onClick={() => setFinDeSemaine(true)}>Fin de semaine</button>
        </div>
      </div>
      <div className="reponse" aria-live="polite">
        {erreur && <p>La simulation ne répond pas.</p>}
        {donnees && (
          <>
            <p className="grand">{mw(donnees.max_mw)}</p>
            <Pastille niveau={donnees.niveau} />
            <p>{SENS[donnees.niveau]} Calcul de la règle simple.</p>
          </>
        )}
      </div>
    </section>
  );
}

export function Accueil() {
  const { donnees, erreur } = useApi<Previsions>("/api/previsions");
  const enSaison = donnees?.jours.some((j) => j.en_saison);
  return (
    <>
      <header className="entete">
        <h1>Fera-t-il assez froid pour faire grimper la demande d'électricité ?</h1>
        <p>Voyez demain et après-demain au Québec, et choisissez quand lancer vos gros appareils.</p>
      </header>
      {erreur && <p className="avis">{erreur}</p>}
      {!donnees && !erreur && <p className="avis">Lecture de la météo…</p>}
      {donnees && !enSaison && (
        <p className="avis">La saison des pointes est terminée. <a href="#/preuves">Rejouez une journée froide.</a></p>
      )}
      {donnees && enSaison && (
        <>
          <div className="cartes">
            {donnees.jours.map((p) => (
              <Carte key={p.date} p={p} seuils={[donnees.seuil_moyen, donnees.seuil_eleve]} />
            ))}
          </div>
          <p className="note">
            Nous comparons deux calculs : la règle simple utilise le froid et le jour de la semaine ; le modèle complet ajoute
            d'autres indices. Le mégawatt (MW) mesure ici la demande de tout le Québec.
          </p>
          <p className="note">
            Le point est le sommet prévu. La bande est la marge d'erreur : la vraie demande y tombe environ 7 jours sur 10.
            Les deux traits sont les limites des niveaux moyen et élevé.
          </p>
          <p className="note">
            <strong>À savoir :</strong> en décembre 2025, la règle simple a manqué les 7 jours élevés et le modèle complet en a
            vu 3. <a href="#/preuves">Voir toutes les erreurs</a>
          </p>
          <p className="note">
            Calculé à {new Date(donnees.calculees_a).toLocaleTimeString("fr-CA", { hour: "2-digit", minute: "2-digit" })}.
            Niveau élevé : au-dessus de {mw(donnees.seuil_eleve)}, un sommet dépassé un jour d'hiver sur dix depuis 2019.
          </p>
        </>
      )}
      <Simulateur />
    </>
  );
}

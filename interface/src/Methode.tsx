const ETAPES = [
  ["Lire la météo", "La température prévue à Montréal, Québec et Sherbrooke, heure par heure."],
  ["Mesurer le froid", "Plus la journée est froide sous 16 °C, plus on chauffe."],
  ["Ajouter le calendrier", "On consomme moins la fin de semaine et les jours de congé."],
  ["Estimer le sommet", "Deux méthodes apprises sur les hivers passés donnent chacune leur sommet et une marge d'erreur."],
  ["Écrire, puis comparer", "Les prévisions entrent au journal avant la journée. La vraie demande arrive après."],
];

export function Methode() {
  return (
    <>
      <header className="entete">
        <h1>Comment ça marche ?</h1>
        <p>Au Québec, le chauffage est surtout électrique. Quand il fait très froid, tout le monde chauffe en même temps.</p>
      </header>
      <ol className="etapes">
        {ETAPES.map(([titre, texte]) => <li key={titre}><h2>{titre}</h2><p>{texte}</p></li>)}
      </ol>
      <section>
        <h2>Ce que l'outil ne fait pas</h2>
        <ul>
          <li>Il n'annonce pas les événements de pointe officiels d'Hydro-Québec.</li>
          <li>Il ne connaît ni votre logement, ni votre tarif, ni votre facture.</li>
          <li>Il se trompe surtout quand la météo change d'ici le lendemain, ou quand le froid dure.</li>
        </ul>
      </section>
      <section>
        <h2>Pour aller plus loin</h2>
        <div className="liens">
          <a href="/guide/"><strong>La documentation</strong><span>Données, protocole, résultats et limites</span></a>
          <a href="/api/docs"><strong>L'API</strong><span>Essayer chaque adresse dans le navigateur</span></a>
          <a href="https://github.com/youssoupha-marega/pointe-hiver"><strong>Le code</strong><span>Python, FastAPI, React et TypeScript</span></a>
        </div>
      </section>
      <section>
        <h2>Sources</h2>
        <p>
          Demande d'électricité : <a href="https://donnees.hydroquebec.com">Hydro-Québec, données ouvertes</a>, <a href="https://creativecommons.org/licenses/by-nc/4.0/deed.fr">CC BY-NC 4.0</a>, usage non commercial.
          Météo : <a href="https://open-meteo.com">Open-Meteo</a>, <a href="https://creativecommons.org/licenses/by/4.0/deed.fr">CC BY 4.0</a>. Les données ont été résumées par jour.
        </p>
      </section>
    </>
  );
}

import { StrictMode, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { Accueil } from "./Accueil";
import { Methode } from "./Methode";
import { Preuves } from "./Preuves";
import "./style.css";

const PAGES = {
  "#/": ["Prévision", Accueil],
  "#/preuves": ["Peut-on s'y fier ?", Preuves],
  "#/methode": ["Comment ça marche", Methode],
} as const;

function Application() {
  const [adresse, setAdresse] = useState(window.location.hash);
  useEffect(() => {
    const changer = () => {
      setAdresse(window.location.hash);
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", changer);
    return () => window.removeEventListener("hashchange", changer);
  }, []);
  const active = adresse in PAGES ? (adresse as keyof typeof PAGES) : "#/";
  const Page = PAGES[active][1];
  return (
    <>
      <nav>
        <a className="marque" href="#/">
          <svg viewBox="0 0 32 32" aria-hidden="true"><path d="M3 25 12 14l5 5L29 6" /></svg>
          Pointe d'hiver
        </a>
        <div>
          {Object.entries(PAGES).map(([lien, [nom]]) => (
            <a key={lien} href={lien} aria-current={lien === active ? "page" : undefined}>{nom}</a>
          ))}
        </div>
      </nav>
      <main><Page /></main>
      <footer>
        <p><strong>Projet indépendant, sans lien avec Hydro-Québec. Seul son avis officiel compte.</strong></p>
        <p>
          Données : Hydro-Québec (CC BY-NC 4.0) et Open-Meteo (CC BY 4.0). Réalisé par{" "}
          <a href="https://www.youssouphamarega.com">Youssoupha Marega</a>.
        </p>
      </footer>
    </>
  );
}

createRoot(document.getElementById("racine")!).render(<StrictMode><Application /></StrictMode>);

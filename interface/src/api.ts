import { useEffect, useState } from "react";

export type Niveau = "faible" | "moyen" | "élevé";

export type Estimation = {
  methode: string;
  max_mw: number;
  bas_mw: number;
  haut_mw: number;
  niveau: Niveau;
};

export type Prevision = {
  date: string;
  jour: string;
  horizon: number;
  en_saison: boolean;
  temperature: number;
  raison: string;
  principale: Estimation;
  comparee: Estimation;
};

export type Previsions = {
  calculees_a: string;
  seuil_moyen: number;
  seuil_eleve: number;
  jours: Prevision[];
};

export type JourPasse = {
  date: string;
  temperature: number;
  reel_mw: number;
  niveau_reel: Niveau;
  principale_mw: number;
  comparee_mw: number;
  seuil_moyen: number;
  seuil_eleve: number;
};

export type LigneJournal = Estimation & {
  emise_le: string;
  date: string;
  horizon: number;
  temperature: number;
  reel_mw: number | null;
};

export type Mesures = {
  jours: number;
  erreur_mw: number;
  biais_mw: number;
  jours_eleves: number;
  vus: number;
  manques: number;
  fausses_alertes: number;
};

export type Evaluation = {
  principale: string;
  comparee: string;
  evaluation: {
    tableau: (Mesures & { methode: string; horizon: number; hiver: number | "tous" })[];
  };
  controle_final: Record<string, Record<string, Mesures>>;
  couverture: Record<string, Record<string, number>>;
};

export type Etat<T> = { donnees?: T; erreur?: string };

/** Lit une adresse de l'API ; garde l'ancien résultat pendant le chargement suivant. */
export function useApi<T>(adresse: string): Etat<T> {
  const [etat, setEtat] = useState<Etat<T>>({});
  useEffect(() => {
    const arret = new AbortController();
    fetch(adresse, { signal: arret.signal })
      .then(async (r) => {
        const corps = await r.json();
        if (!r.ok) throw new Error(typeof corps.detail === "string" ? corps.detail : "Réponse invalide.");
        setEtat({ donnees: corps });
      })
      .catch((e: Error) => {
        if (e.name !== "AbortError") setEtat({ erreur: e.message });
      });
    return () => arret.abort();
  }, [adresse]);
  return etat;
}

const nombre = new Intl.NumberFormat("fr-CA");
export const mw = (v: number) => `${nombre.format(Math.round(v / 100) * 100)} MW`;
export const mwExact = (v: number) => `${nombre.format(v)} MW`;
export const degres = (v: number) => `${String(Math.round(v)).replace("-", "−")} °C`;

export const dateLongue = (iso: string) =>
  new Date(`${iso}T12:00`).toLocaleDateString("fr-CA", { weekday: "long", day: "numeric", month: "long" });

export const dateCourte = (iso: string) =>
  new Date(`${iso}T12:00`).toLocaleDateString("fr-CA", { day: "numeric", month: "short", year: "numeric" });

export const NOMS: Record<string, string> = {
  froid_seul: "Froid seul",
  degres_jours_et_jour: "Règle simple",
  ridge: "Modèle complet",
  arbres: "Arbres de décision",
};

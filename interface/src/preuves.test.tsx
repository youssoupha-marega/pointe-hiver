import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { Accueil } from "./Accueil";
import { Courbe } from "./Courbe";
import { Jeu } from "./Preuves";
import type { JourPasse, Niveau } from "./api";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

const jour = (date: string, reel_mw: number, niveau_reel: Niveau): JourPasse => ({
  date, reel_mw, niveau_reel, temperature: -12, principale_mw: 36000, comparee_mw: 36000, seuil_moyen: 32000, seuil_eleve: 35000,
});

test("le jeu compte les points du visiteur et des deux méthodes", () => {
  render(<Jeu jours={[jour("2025-01-20", 37000, "élevé"), jour("2025-01-21", 33000, "moyen"), jour("2025-01-22", 28000, "faible")]} />);
  for (let i = 0; i < 3; i++) {
    fireEvent.click(screen.getByRole("button", { name: "élevé" }));
    if (i < 2) fireEvent.click(screen.getByRole("button", { name: "Journée suivante" }));
  }
  expect(screen.getByText("Vous : 1 sur 3. Règle simple : 1. Modèle complet : 1.")).toBeTruthy();
});

test("la courbe se lit au clavier", () => {
  render(<Courbe seuil={35000} points={[{ date: "2025-01-20", prevu: 36000, reel: 37000 }, { date: "2025-01-21", prevu: 31000, reel: 30000 }]} />);
  fireEvent.keyDown(screen.getByRole("img"), { key: "ArrowRight" });
  expect(document.querySelector(".lecture")!.textContent).toMatch(/30.000 MW en réalité, 31.000 MW prévus/);
});

test("une météo absente donne un message clair, sans prévision inventée", async () => {
  vi.stubGlobal("fetch", async (adresse: string) =>
    adresse.includes("previsions")
      ? new Response(JSON.stringify({ detail: "Prévision indisponible : la météo n'a pas pu être lue." }), { status: 503 })
      : new Response(JSON.stringify({ max_mw: 38000, bas_mw: 37000, haut_mw: 40000, niveau: "élevé", methode: "x" })),
  );
  render(<Accueil />);
  expect(await screen.findByText(/Prévision indisponible/)).toBeTruthy();
  expect(screen.queryByText("Demain")).toBeNull();
});

import { useId, useState, type KeyboardEvent, type PointerEvent } from "react";
import { dateCourte, mw } from "./api";

export type Point = { date: string; prevu: number; reel: number };

const L = 760;
const H = 300;
const MARGE = { haut: 14, droite: 12, bas: 30, gauche: 58 };

/** Demande prévue et réelle, jour par jour, avec la limite du niveau élevé. */
export function Courbe({ points, seuil }: { points: Point[]; seuil: number }) {
  const [choisi, setChoisi] = useState<number | null>(null);
  const titre = useId();
  if (!points.length) return null;

  const valeurs = points.flatMap((p) => [p.prevu, p.reel]).concat(seuil);
  const bas = Math.floor(Math.min(...valeurs) / 5000) * 5000;
  const haut = Math.ceil(Math.max(...valeurs) / 5000) * 5000;
  const x = (i: number) =>
    MARGE.gauche + (i / Math.max(1, points.length - 1)) * (L - MARGE.gauche - MARGE.droite);
  const y = (v: number) => MARGE.haut + ((haut - v) / (haut - bas)) * (H - MARGE.haut - MARGE.bas);
  const trace = (cle: "prevu" | "reel") =>
    points.map((p, i) => `${i ? "L" : "M"}${x(i).toFixed(1)} ${y(p[cle]).toFixed(1)}`).join("");
  const graduations = Array.from({ length: (haut - bas) / 5000 + 1 }, (_, i) => bas + i * 5000);
  const debutsDeMois = points.flatMap((p, i) => (i === 0 || p.date.endsWith("-01") ? [i] : []));

  function viser(e: PointerEvent<SVGSVGElement>) {
    const cadre = e.currentTarget.getBoundingClientRect();
    const part = (((e.clientX - cadre.left) / cadre.width) * L - MARGE.gauche) / (L - MARGE.gauche - MARGE.droite);
    setChoisi(Math.min(points.length - 1, Math.max(0, Math.round(part * (points.length - 1)))));
  }

  function clavier(e: KeyboardEvent) {
    const pas = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (!pas) return;
    e.preventDefault();
    setChoisi((c) => Math.min(points.length - 1, Math.max(0, (c ?? 0) + pas)));
  }

  const p = choisi === null ? null : points[choisi];
  return (
    <figure className="courbe">
      <figcaption id={titre} className="legende">
        <span><i className="trait reel" />Demande réelle</span>
        <span><i className="trait prevu" />Prévision de la veille</span>
        <span><i className="trait seuil" />Limite du niveau élevé</span>
      </figcaption>
      <div className="lecture" aria-live="polite">
        {p ? (
          <><strong>{dateCourte(p.date)}</strong> : {mw(p.reel)} en réalité, {mw(p.prevu)} prévus</>
        ) : (
          "Touchez la courbe pour lire une journée."
        )}
      </div>
      <svg viewBox={`0 0 ${L} ${H}`} role="img" aria-labelledby={titre} tabIndex={0}
        onPointerMove={viser} onPointerDown={viser} onPointerLeave={() => setChoisi(null)} onKeyDown={clavier}>
        {graduations.map((g) => (
          <g key={g}>
            <line x1={MARGE.gauche} x2={L - MARGE.droite} y1={y(g)} y2={y(g)} className="grille" />
            <text x={MARGE.gauche - 8} y={y(g) + 4} textAnchor="end">{(g / 1000).toFixed(0)} 000</text>
          </g>
        ))}
        {debutsDeMois.map((i) => (
          <text key={i} x={x(i)} y={H - 8}>
            {new Date(`${points[i].date}T12:00`).toLocaleDateString("fr-CA", { month: "short" })}
          </text>
        ))}
        <line x1={MARGE.gauche} x2={L - MARGE.droite} y1={y(seuil)} y2={y(seuil)} className="limite" />
        <path d={trace("reel")} className="ligne reel" />
        <path d={trace("prevu")} className="ligne prevu" />
        {p && choisi !== null && (
          <g>
            <line x1={x(choisi)} x2={x(choisi)} y1={MARGE.haut} y2={H - MARGE.bas} className="viseur" />
            <circle cx={x(choisi)} cy={y(p.reel)} r={5} className="point reel" />
            <circle cx={x(choisi)} cy={y(p.prevu)} r={5} className="point prevu" />
          </g>
        )}
      </svg>
    </figure>
  );
}

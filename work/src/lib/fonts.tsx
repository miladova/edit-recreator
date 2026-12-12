import { staticFile } from 'remotion';

/** Registers the caption face from public/fonts (referenced through Remotion's static server). */
export const Fonts = () => {
  const face = (file: string, weight: number) =>
    `@font-face{font-family:'Cormorant Garamond';src:url('${staticFile(`/fonts/${file}`)}') format('woff2');font-weight:${weight};font-style:italic;font-display:block;}`;
  return (
    <style>{`${face('cg400i.woff2', 400)}${face('cg500i.woff2', 500)}${face('cg600i.woff2', 600)}`}</style>
  );
};

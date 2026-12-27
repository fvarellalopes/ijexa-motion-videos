import {
  AbsoluteFill,
  Easing,
  Img,
  Interactive,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { wipe } from "@remotion/transitions/wipe";

type Guide = {
  readonly image: string;
  readonly title: string;
  readonly accent: string;
  readonly background: string;
  readonly note: string;
};

const guides: readonly Guide[] = [
  { image: "guides/maria-navalha-01.png", title: "MARIA NAVALHA", accent: "#f4b86d", background: "#170d10", note: "foto real · manequim" },
  { image: "guides/maria-mulambo-01.png", title: "MARIA MULAMBO", accent: "#d59be8", background: "#120c17", note: "foto real · manequim" },
  { image: "guides/maria-navalha-06.png", title: "DETALHE DA PEÇA", accent: "#f4b86d", background: "#170d10", note: "contas e pingentes na foto" },
  { image: "guides/maria-mulambo-02.png", title: "UMA GUIA CONTÍNUA", accent: "#d59be8", background: "#120c17", note: "estudo de motion · sem alterar a peça" },
];

export const GuideScene: React.FC<{ readonly guide: Guide }> = ({ guide }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill style={{ backgroundColor: guide.background, color: "white" }}>
      <div style={{ position: "absolute", inset: 0, background: `radial-gradient(circle at 50% 42%, ${guide.accent}24 0%, transparent 44%)` }} />
      <div style={{ position: "absolute", left: 74, top: 122, fontFamily: "Arial, sans-serif", fontWeight: 700, letterSpacing: 8, fontSize: 22, color: guide.accent, opacity: interpolate(frame, [0, 12], [0, 1], { extrapolateRight: "clamp" }) }}>
        CONTAS DE IJEXÁ
      </div>
      <div style={{ position: "absolute", left: 58, top: 230, width: 964, height: 1030, border: `2px solid ${guide.accent}66`, backgroundColor: "#00000033", overflow: "hidden", scale: interpolate(frame, [0, 18, 75], [0.88, 1, 1.04], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) }), rotate: interpolate(frame, [0, 18], ["-2deg", "0deg"], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) }) }}>
        <Img name="Foto real da guia" src={staticFile(guide.image)} style={{ width: 900, height: 900, objectFit: "contain", position: "absolute", left: 32, top: 52 }} />
      </div>
      <Interactive.Div name="Título da cena" style={{ position: "absolute", left: 74, top: 1360, width: 920, fontFamily: "Arial, sans-serif", fontWeight: 800, fontSize: 68, lineHeight: 0.98, letterSpacing: -2, color: "white", opacity: interpolate(frame, [10, 22], [0, 1], { extrapolateRight: "clamp" }), translate: interpolate(frame, [10, 22], ["0px 34px", "0px 0px"], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) }) }}>
        {guide.title}
      </Interactive.Div>
      <div style={{ position: "absolute", left: 76, bottom: 124, fontFamily: "Arial, sans-serif", fontSize: 26, color: "#ffffffaa", opacity: interpolate(frame, [22, 34, 70, 75], [0, 1, 1, 0], { extrapolateRight: "clamp" }) }}>{guide.note}</div>
      <div style={{ position: "absolute", right: 76, bottom: 124, fontFamily: "Arial, sans-serif", fontSize: 24, color: guide.accent, opacity: interpolate(frame, [14, 28, 70, 75], [0, 1, 1, 0], { extrapolateRight: "clamp" }) }}>0{Math.round(frame / fps)}</div>
    </AbsoluteFill>
  );
};

export const MyComponent: React.FC = () => (
  <TransitionSeries>
    <TransitionSeries.Sequence name="Entrada Maria Navalha" durationInFrames={75}><GuideScene guide={guides[0]} /></TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={slide({ direction: "from-right" })} timing={linearTiming({ durationInFrames: 12 })} />
    <TransitionSeries.Sequence name="Entrada Maria Mulambo" durationInFrames={75}><GuideScene guide={guides[1]} /></TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={wipe({ direction: "from-left" })} timing={linearTiming({ durationInFrames: 12 })} />
    <TransitionSeries.Sequence name="Detalhe Maria Navalha" durationInFrames={75}><GuideScene guide={guides[2]} /></TransitionSeries.Sequence>
    <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 12 })} />
    <TransitionSeries.Sequence name="Fecho de estudo" durationInFrames={75}><GuideScene guide={guides[3]} /></TransitionSeries.Sequence>
  </TransitionSeries>
);

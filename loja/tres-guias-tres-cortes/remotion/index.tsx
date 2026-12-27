import {AbsoluteFill, Audio, Composition, Easing, Img, interpolate, registerRoot, Sequence, staticFile, useCurrentFrame} from "remotion";
import "./estilo.css";

const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const ease = Easing.bezier(.2, .76, .26, 1);

function Macro({center, size, drift, tall = false, opening = false}: {
  center: [number, number]; size: number; drift: [number, number]; tall?: boolean; opening?: boolean;
}) {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [0, 56], [0, 1], {...clamp, easing: ease});
  const anchor = opening ? 560 : tall ? 740 : 715;
  return <div className={tall ? "photo tall" : "photo"}>
    <Img src={staticFile("mulambo-close.jpg")} style={{
      position: "absolute", width: size, height: size,
      left: 540 - size * center[0] + drift[0] * progress,
      top: anchor - size * center[1] + drift[1] * progress,
    }}/>
  </div>;
}

function Portrait({closing = false}: {closing?: boolean}) {
  const frame = useCurrentFrame();
  const settle = interpolate(frame, [0, 32], [1.06, 1], {...clamp, easing: ease});
  return <AbsoluteFill className={closing ? "portrait final" : "portrait"}>
    <div className="light"/>
    <div className="halo"/>
    <Img className="silhouette" src={staticFile("mulambo-recorte.png")} style={{scale: settle}}/>
    {closing ? <div className="credit">CONTAS DE IJEXÁ</div> :
      <div className="hero"><span>MARIA</span><br/>MULAMBO</div>}
  </AbsoluteFill>;
}

function Film() {
  return <AbsoluteFill className="film">
    <Sequence name="Rosas no manequim" from={0} durationInFrames={46}>
      <Macro center={[.51, .25]} size={2300} drift={[-75, 35]} opening/>
      <div className="hero"><span>MARIA</span><br/>MULAMBO</div>
    </Sequence>
    <Sequence name="Pingentes" from={46} durationInFrames={44}>
      <Macro center={[.52, .78]} size={2380} drift={[48, -66]}/>
    </Sequence>
    <Sequence name="Contas" from={90} durationInFrames={44}>
      <Macro center={[.40, .42]} size={2050} drift={[72, 50]} tall/>
    </Sequence>
    <Sequence name="Plano inteiro" from={134} durationInFrames={83}>
      <Portrait/>
    </Sequence>
    <Sequence name="Assinatura" from={217} durationInFrames={71}>
      <Portrait closing/>
    </Sequence>
    <Audio src={staticFile("mulambo.wav")}/>
  </AbsoluteFill>;
}

registerRoot(() => <Composition id="MariaMulamboV2" component={Film}
  width={1080} height={1920} fps={30} durationInFrames={288}/>);

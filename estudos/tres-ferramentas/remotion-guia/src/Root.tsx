import { Composition } from "remotion";
import { MyComponent } from "./Composition";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Guias-Kinetic"
      component={MyComponent}
      durationInFrames={264}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{}}
    />
  );
};

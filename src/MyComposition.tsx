import { AbsoluteFill, useCurrentFrame } from "remotion";

export const MyComposition = () => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "white",
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      <h1
        style={{
          fontSize: "100px",
          fontWeight: "bold",
          color: "#0066ff",
          opacity: Math.min(1, frame / 30),
        }}
      >
        Welcome to Remotion
      </h1>
    </AbsoluteFill>
  );
};

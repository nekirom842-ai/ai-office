import {
  AbsoluteFill,
  Composition,
  interpolate,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const FPS = 30;

// T043 sample telops (Japanese), 5 x 6 seconds = 30 seconds
const TELOPS: { text: string; from: number; dur: number }[] = [
  { text: "ねきログ 動画テスト", from: 0, dur: 6 },
  { text: "Remotionで字幕を入れています", from: 6, dur: 6 },
  { text: "縦型 1080×1920・30秒", from: 12, dur: 6 },
  { text: "背景はffmpegのテスト映像", from: 18, dur: 6 },
  { text: "ご視聴ありがとうございました", from: 24, dur: 6 },
];

const Telop: React.FC<{ text: string }> = ({ text }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 14 } });
  const fadeOut = interpolate(
    frame,
    [durationInFrames - 8, durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );
  return (
    <AbsoluteFill
      style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 360 }}
    >
      <div
        style={{
          fontFamily: '"Yu Gothic", "Meiryo", sans-serif',
          fontWeight: 900,
          fontSize: 76,
          lineHeight: 1.3,
          color: "#ffffff",
          WebkitTextStroke: "10px #111",
          paintOrder: "stroke fill",
          background: "rgba(0,0,0,0.45)",
          borderRadius: 24,
          padding: "24px 40px",
          maxWidth: 960,
          textAlign: "center",
          opacity: fadeOut,
          transform: `scale(${0.8 + 0.2 * pop})`,
        }}
      >
        {text}
      </div>
    </AbsoluteFill>
  );
};

export const MyComponent: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <OffthreadVideo src={staticFile("bg.mp4")} />
      {TELOPS.map((t) => (
        <Sequence key={t.from} from={t.from * FPS} durationInFrames={t.dur * FPS}>
          <Telop text={t.text} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

export const MyComposition = () => {
  return (
    <Composition
      id="MyComp"
      component={MyComponent}
      durationInFrames={30 * FPS}
      fps={FPS}
      width={1080}
      height={1920}
    />
  );
};

import profile from "./scene.json";
import React, { useLayoutEffect, useRef } from "react";
import {
  Composition,
  registerRoot,
  delayRender,
  continueRender,
  cancelRender,
  useCurrentFrame,
  useVideoConfig,
  staticFile,
} from "remotion";
import { Audio } from "@remotion/media";
import { render } from "./picture";
let loaded,
  assets = {};
if (typeof document !== "undefined") {
  const hold = delayRender("Loading portrait and type");
  loaded = Promise.all([
    ...[
      "avatar",
      "plate",
      "cut",
      "shadow",
      "still",
      ...(profile.fingers ? ["fingers"] : []),
      ...(profile.blink ? ["lids"] : []),
      ...(profile.top ? ["top"] : []),
      ...(profile.tabs ? ["tabs"] : []),
    ].map(async (id) => {
      const photo = new Image();
      photo.src = staticFile(id + ".png");
      await photo.decode();
      assets[id] = photo;
    }),
    ...(profile.fonts ? ["400", "700"] : []).map(async (weight) => {
      const face = new FontFace(
        "PageUI",
        "url(" + staticFile(weight + ".otf") + ")",
        { weight },
      );
      await face.load();
      document.fonts.add(face);
    }),
  ])
    .then(() => continueRender(hold))
    .catch(cancelRender);
}
const Demo = () => {
  const f = useCurrentFrame(),
    { width, height, fps } = useVideoConfig(),
    cv = useRef();
  useLayoutEffect(() => {
    const handle = delayRender("Canvas pass");
    loaded
      .then(() => {
        if (cv.current) {
          render(cv.current.getContext("2d"), f / fps, assets, width / 1080);
        }
        continueRender(handle);
      })
      .catch(cancelRender);
  }, [f, width, height, fps]);
  return (
    <div style={{ width, height, background: "#040405" }}>
      <canvas width={width} height={height} ref={cv} />
      <Audio src={staticFile("mix.wav")} />
    </div>
  );
};
const Root = () => (
  <>
    <Composition
      id="Badge"
      component={Demo}
      durationInFrames={960}
      width={1080}
      height={1920}
      fps={60}
    />
    <Composition
      id="Draft"
      component={Demo}
      durationInFrames={320}
      width={432}
      height={768}
      fps={20}
    />
  </>
);
registerRoot(Root);

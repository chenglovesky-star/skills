const fs = require("fs"),
  os = require("os"),
  path = require("path"),
  { execFileSync } = require("child_process");
const draft = process.argv.includes("--draft");
fs.mkdirSync("preview", { recursive: true });
const args = [
  "render",
  "src/Root.jsx",
  draft ? "Draft" : "Badge",
  draft ? "preview/draft.mp4" : "preview/render.mp4",
  "--color-space=bt709",
  "--codec=h264",
  "--crf=15",
  "--jpeg-quality=98",
  "--pixel-format=yuv420p",
  "--audio-bitrate=256k",
  "--concurrency=4",
  "--overwrite",
];
const root = path.join(os.homedir(), "Library/Caches/ms-playwright");
let browser = process.env.REMOTION_BROWSER;
if (!browser && fs.existsSync(root)) {
  for (const dir of fs
    .readdirSync(root)
    .filter((x) => x.startsWith("chromium_headless_shell-"))
    .sort()
    .reverse()) {
    const candidate = path.join(
      root,
      dir,
      "chrome-headless-shell-mac-" + (os.arch() === "arm64" ? "arm64" : "x64"),
      "chrome-headless-shell",
    );
    if (fs.existsSync(candidate)) {
      browser = candidate;
      break;
    }
  }
}
if (browser) args.push("--browser-executable=" + browser);
execFileSync(
  process.execPath,
  ["node_modules/@remotion/cli/remotion-cli.js", ...args],
  { stdio: "inherit" },
);

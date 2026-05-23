from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE_HTML = ROOT / "info-edu-ui.html"
TARGET = ROOT / "react-ui"


def section_between(text: str, start: str, end: str) -> str:
    s = text.index(start) + len(start)
    e = text.index(end, s)
    return text[s:e].strip()


def screen_chunk(text: str, start_marker: str, next_marker: str) -> str:
    s = text.index(start_marker)
    e = text.index(next_marker, s)
    return text[s:e].rstrip()


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def jsx_component(name: str, html: str) -> str:
    safe_html = html.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")
    return f"""import React from "react";

const html = `{safe_html}`;

export default function {name}() {{
  return <div dangerouslySetInnerHTML={{{{ __html: html }}}} />;
}}
"""


def main() -> None:
    html = SOURCE_HTML.read_text(encoding="utf-8")

    style_block = section_between(html, "<style>", "</style>")
    script_block = section_between(html, "<script>", "</script>")

    screen_bar = screen_chunk(
        html,
        '<div class="screen-bar">',
        '<div id="screen-landing" class="screen active">',
    )
    landing = screen_chunk(
        html,
        '<div id="screen-landing" class="screen active">',
        '<div id="screen-dashboard" class="screen">',
    )
    dashboard = screen_chunk(
        html,
        '<div id="screen-dashboard" class="screen">',
        '<div id="screen-subjects" class="screen">',
    )
    subjects = screen_chunk(
        html,
        '<div id="screen-subjects" class="screen">',
        '<div id="screen-chapter" class="screen">',
    )
    chapter = screen_chunk(
        html,
        '<div id="screen-chapter" class="screen">',
        '<div id="screen-quiz" class="screen">',
    )
    quiz = screen_chunk(
        html,
        '<div id="screen-quiz" class="screen">',
        '<div id="screen-design" class="screen">',
    )
    design = screen_chunk(
        html,
        '<div id="screen-design" class="screen">',
        "<script>",
    )

    write(TARGET / "src/styles/infoEdu.css", style_block + "\n")
    write(TARGET / "public/info-edu-runtime.js", script_block + "\n")
    write(TARGET / "public/assets/.gitkeep", "")

    write(TARGET / "src/components/ScreenBar.jsx", jsx_component("ScreenBar", screen_bar))
    write(TARGET / "src/pages/LandingPage.jsx", jsx_component("LandingPage", landing))
    write(TARGET / "src/pages/DashboardPage.jsx", jsx_component("DashboardPage", dashboard))
    write(TARGET / "src/pages/SubjectsPage.jsx", jsx_component("SubjectsPage", subjects))
    write(TARGET / "src/pages/ChapterPage.jsx", jsx_component("ChapterPage", chapter))
    write(TARGET / "src/pages/QuizPage.jsx", jsx_component("QuizPage", quiz))
    write(TARGET / "src/pages/DesignPage.jsx", jsx_component("DesignPage", design))

    app_jsx = """import React, { useEffect } from "react";
import "./styles/infoEdu.css";
import ScreenBar from "./components/ScreenBar";
import LandingPage from "./pages/LandingPage";
import DashboardPage from "./pages/DashboardPage";
import SubjectsPage from "./pages/SubjectsPage";
import ChapterPage from "./pages/ChapterPage";
import QuizPage from "./pages/QuizPage";
import DesignPage from "./pages/DesignPage";

export default function App() {
  useEffect(() => {
    const existing = document.querySelector('script[data-info-edu-runtime="1"]');
    if (existing) return;
    const script = document.createElement("script");
    script.src = "/info-edu-runtime.js";
    script.async = false;
    script.dataset.infoEduRuntime = "1";
    document.body.appendChild(script);
  }, []);

  return (
    <>
      <ScreenBar />
      <LandingPage />
      <DashboardPage />
      <SubjectsPage />
      <ChapterPage />
      <QuizPage />
      <DesignPage />
    </>
  );
}
"""
    write(TARGET / "src/App.jsx", app_jsx)

    main_jsx = """import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
"""
    write(TARGET / "src/main.jsx", main_jsx)

    index_html = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Info Edu React UI</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link
      href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,300;12..96,400;12..96,500;12..96,600;12..96,700;12..96,800&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;1,9..40,300&display=swap"
      rel="stylesheet"
    />
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
"""
    write(TARGET / "index.html", index_html)

    package_json = """{
  "name": "info-edu-react-ui",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  "devDependencies": {
    "vite": "^5.4.10"
  }
}
"""
    write(TARGET / "package.json", package_json)

    readme = """# Info Edu React UI

Converted from `info-edu-ui.html` into React pages/components while preserving
existing UI behavior and backend API calls.

## Run

```bash
cd react-ui
npm install
npm run dev
```

API base is still controlled inside `public/info-edu-runtime.js`.
"""
    write(TARGET / "README.md", readme)


if __name__ == "__main__":
    main()

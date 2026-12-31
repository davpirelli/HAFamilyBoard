import { defineConfig } from "vite";

// Un solo file JS, scritto dove l'integrazione lo serve a Home Assistant
export default defineConfig({
  css: { preprocessorOptions: { scss: { api: "modern-compiler" } } },
  build: {
    target: "es2022", // serve per await a livello di modulo
    lib: {
      entry: "src/index.js",
      formats: ["es"],
      fileName: () => "familyboard-cards.js",
    },
    outDir: "../custom_components/familyboard/www",
    emptyOutDir: true,
  },
});

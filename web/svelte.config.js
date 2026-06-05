import adapter from '@sveltejs/adapter-static'
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte'

export default {
  preprocess: vitePreprocess(),
  kit: {
    adapter: adapter({
      pages: 'dist',
      assets: 'dist',
      fallback: 'index.html',
    }),
    prerender: {
      handleHttpError: ({ status, path }) => {
        if (path.endsWith('.png') || path.endsWith('.ico')) return
        throw new Error(`${status} ${path}`)
      },
    },
  },
}

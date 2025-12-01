import vue from '@vitejs/plugin-vue'
import fs from 'fs'
import path from 'path'
import { visualizer } from 'rollup-plugin-visualizer'
import { defineConfig, loadEnv } from 'vite'
import viteCompression from 'vite-plugin-compression'

// Plugin para generar webpack-stats.json compatible con django-webpack-loader
function djangoWebpackStatsPlugin() {
  return {
    name: 'django-webpack-stats',
    apply: 'build',
    writeBundle(options, bundle) {
      const stats = {
        status: 'done',
        publicPath: '/static/',
        chunks: {
          app: []
        }
      }

      // Procesar los archivos del bundle
      Object.keys(bundle).forEach(fileName => {
        const file = bundle[fileName]
        
        if (file.type === 'chunk' || file.type === 'asset') {
          const ext = path.extname(fileName)
          const isJs = ext === '.js'
          const isCss = ext === '.css'
          
          if (isJs || isCss) {
            // Determinar el tipo de chunk
            let chunkName = 'app'
            
            if (fileName.includes('vendor') || fileName.includes('node_modules')) {
              chunkName = 'vendor'
            } else if (fileName.includes('manifest')) {
              chunkName = 'manifest'
            }
            
            if (!stats.chunks[chunkName]) {
              stats.chunks[chunkName] = []
            }
            
            stats.chunks[chunkName].push({
              name: fileName,
              publicPath: `/static/${fileName}`,
              path: path.resolve(options.dir || 'dist', fileName)
            })
          }
        }
      })

      // Escribir el archivo webpack-stats.json
      const statsPath = path.resolve(process.cwd(), 'webpack-stats.json')
      fs.writeFileSync(statsPath, JSON.stringify(stats, null, 2))
      console.log('✓ webpack-stats.json generado correctamente')
    }
  }
}

export default defineConfig(({ mode }) => {
  // Cargar las variables de entorno según el modo
  const env = loadEnv(mode, process.cwd(), '')
  
  const isDev = mode === 'development'
  const isProduction = mode === 'production'
  const isMobile = mode === 'mobile'
  const shouldAnalyze = process.env.ANALYZE === 'true'

  return {
    // Base path para producción (donde Django sirve los estáticos)
    // Para mobile/Capacitor, usar rutas relativas
    base: isMobile ? './' : (isProduction ? '/static/' : '/'),
    
    // Mantener root siempre en backend/ para consistencia
    root: process.cwd(),
    
    plugins: [
      vue(),
      !isDev && !isMobile && djangoWebpackStatsPlugin(),
      !isDev && !isMobile && viteCompression({
        algorithm: 'gzip',
        ext: '.gz',
        threshold: 10240, // Solo comprimir archivos > 10KB
        deleteOriginFile: false,
        filter: /\.(js|mjs|json|css|html)$/i // Solo comprimir archivos específicos
      }),
      shouldAnalyze && visualizer({
        open: true,
        gzipSize: true,
        brotliSize: true,
        filename: 'dist/stats.html'
      })
    ].filter(Boolean),
    
    resolve: {
      alias: {
        '@': path.resolve(process.cwd(), 'frontend'),
        '@media': path.resolve(process.cwd(), 'media'),
        '@public': path.resolve(process.cwd(), 'public'),
        'vue': 'vue/dist/vue.esm-bundler.js'
      },
      extensions: ['.js', '.vue', '.json', '.ts']
    },
    
    define: {
      __VUE_OPTIONS_API__: true,
      __VUE_PROD_DEVTOOLS__: false,
      __VUE_PROD_HYDRATION_MISMATCH_DETAILS__: false
    },
    
    server: {
      port: 8080,
      host: true,
      // Configuración para servir archivos estáticos correctamente
      fs: {
        strict: false,
        // Permitir servir archivos desde el directorio padre (backend/)
        allow: [path.resolve(process.cwd(), '..')]
      },
      // Proxy para desarrollo con el backend Django
      proxy: isDev ? {
        '/api': {
          target: env.VITE_API_TARGET || 'http://localhost:8000',
          changeOrigin: true,
          secure: false, // Permitir certificados autofirmados si es necesario
          rewrite: (path) => path
        },
        // Solo hacer proxy de /media/farmlands, no /media/icon (se sirve localmente)
        '^/media/farmlands/.*': {
          target: env.VITE_API_TARGET || 'http://localhost:8000',
          changeOrigin: true,
          secure: false
        },
        '^/media/aemet/.*': {
          target: env.VITE_API_TARGET || 'http://localhost:8000',
          changeOrigin: true,
          secure: false
        }
      } : undefined
    },
    
    build: {
      outDir: 'dist',
      assetsDir: 'assets', // Cambiar de 'static' a 'assets' para evitar confusión
      emptyOutDir: true,
      manifest: false, // No necesitamos el manifest de Vite, usamos webpack-stats.json
      copyPublicDir: true, // NO copiar la carpeta public/ (son archivos de Django)
      sourcemap: isDev,
      minify: !isDev ? 'terser' : false,
      
      terserOptions: !isDev ? {
        compress: {
          drop_console: true,
          drop_debugger: true,
          pure_funcs: ['console.log', 'console.info', 'console.debug']
        }
      } : undefined,
      
      rollupOptions: {
        input: path.resolve(process.cwd(), 'index.html'),
        output: {
          // Nombres de archivos consistentes para webpack-loader
          entryFileNames: 'assets/js/[name].[hash].js',
          chunkFileNames: (chunkInfo) => {
            // Vendor chunk para dependencias
            if (chunkInfo.name.includes('node_modules') || 
                chunkInfo.name === 'vendor') {
              return 'assets/js/vendor.[hash].js'
            }
            return 'assets/js/[name].[hash].js'
          },
          assetFileNames: (assetInfo) => {
            // Organizar assets por tipo
            const name = assetInfo.name || ''
            if (name.endsWith('.css')) {
              return 'assets/css/[name].[hash][extname]'
            }
            if (/\.(png|jpe?g|gif|svg|webp|ico)$/.test(name)) {
              return 'assets/images/[name].[hash][extname]'
            }
            if (/\.(woff2?|eot|ttf|otf)$/.test(name)) {
              return 'assets/fonts/[name].[hash][extname]'
            }
            return 'assets/[name].[hash][extname]'
          },
          
          // Separación de chunks para optimización
          manualChunks: (id) => {
            // Vendor chunk para node_modules
            if (id.includes('node_modules')) {
              // Separar librerías grandes en sus propios chunks
              if (id.includes('leaflet')) {
                return 'leaflet'
              }
              if (id.includes('element-plus')) {
                return 'element-plus'
              }
              if (id.includes('echarts') || id.includes('vue-echarts')) {
                return 'echarts'
              }
              if (id.includes('axios')) {
                return 'axios'
              }
              // Resto de dependencias en vendor
              return 'vendor'
            }
          }
        }
      },
      
      // Configuración de chunks
      chunkSizeWarningLimit: 1000, // 1MB
      
      // Optimizaciones adicionales
      cssCodeSplit: true,
      assetsInlineLimit: 4096 // 4KB - inline assets pequeños
    },
    
    // Optimización de dependencias
    optimizeDeps: {
      include: [
        'vue',
        'vue-router',
        'pinia',
        'axios',
        'element-plus',
        'dayjs',
        'lodash-es'
      ],
      exclude: [
        'leaflet' // Lazy load
      ]
    },
    
    // CSS
    css: {
      preprocessorOptions: {
        scss: {
          additionalData: '',
          api: 'modern-compiler'
        }
      },
      devSourcemap: isDev
    }
  }
})

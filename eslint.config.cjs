// Minimal ESLint flat config to allow `npm run lint` with ESLint v9
// This file intentionally minimal: it enables the Vue plugin parser and
// ignores common build/output directories. You can expand rules later.
module.exports = [
  // Global ignores
  {
    ignores: [
      'node_modules/**',
      'dist/**',
      'public/**',
      'venv/**',
      'logs/**'
    ]
  },

  // JS/TS/Vue files: basic language options and Vue plugin
  {
    files: ['**/*.js', '**/*.ts', '**/*.vue'],
    languageOptions: {
      // Use vue-eslint-parser for .vue SFCs, and use @typescript-eslint/parser for TS scripts
      parser: require('vue-eslint-parser'),
      parserOptions: {
        ecmaVersion: 2020,
        sourceType: 'module',
        // Let vue-eslint-parser delegate <script lang="ts"> blocks to the TS parser
        parser: require.resolve('@typescript-eslint/parser')
      }
    },
    plugins: {
      vue: require('eslint-plugin-vue'),
      import: require('eslint-plugin-import'),
      '@typescript-eslint': require('@typescript-eslint/eslint-plugin')
    },
    rules: {
      // JAVASCRIPT (migrated from airbnb-base - disabled during migration)
      'comma-dangle': 'off',
      'no-prototype-builtins': 'off',

      // VUE (migrated from old config - disabled during migration)
      'vue/script-indent': 'off',
      'vue/max-attributes-per-line': 'off',
      'vue/html-closing-bracket-newline': 'off',
      'vue/html-indent': 'off',
      'vue/html-self-closing': 'off',

      // eslint-plugin-import having issues with alias and other imports
      'import/extensions': 'off',
      'import/no-unresolved': 'off',

      // enable console for development
      'no-console': 'off',
      'prefer-template': 'off',

      // Enable a small set of rules (you can expand later). Disable strict enforcement during migration.
      'import/prefer-default-export': 'off'
    }
  },

  // Overrides for .vue files
  {
    files: ['**/*.vue'],
    rules: {
      indent: 'off'
    }
  }
];

import { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.agroair.platform',
  appName: 'AgroAir Platform',
  webDir: 'dist',
  server: {
    androidScheme: 'https',
    allowNavigation: [
      'https://agroairplatform.es/',
      'http://localhost:8000/*',
      'https://maps.googleapis.com/*'
    ]
  },
  android: {
    allowMixedContent: true
  },
  plugins: {
    StatusBar: {
      style: 'DEFAULT',
      overlaysWebView: false
    },
    SplashScreen: {
      launchAutoHide: true,
      backgroundColor: '#000000',
      androidSplashResourceName: 'splash',
      androidScaleType: 'CENTER_CROP',
      showSpinner: false
    }
  }
};

export default config;
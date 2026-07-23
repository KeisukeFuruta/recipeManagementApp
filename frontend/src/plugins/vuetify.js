import 'vuetify/styles'
import '@mdi/font/css/materialdesignicons.css'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'

export default createVuetify({
  components,
  directives,
  icons: {
    defaultSet: 'mdi',
  },
  theme: {
    defaultTheme: 'warm',
    themes: {
      warm: {
        dark: false,
        colors: {
          primary: '#FF8A65',
          'primary-darken-1': '#F4511E',
          secondary: '#FFCC80',
          background: '#FFF8F1',
        },
      },
    },
  },
})

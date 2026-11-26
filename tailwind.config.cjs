module.exports = {
  content: ['./templates/**/*.html', './core/forms.py'],
  darkMode: 'class',
  theme: { extend: {
    fontFamily: { sans: ['Geist', 'system-ui', 'sans-serif'] },
    colors: {
      gray: { 50:'#f6f8f5',100:'#edf2ed',200:'#e2ebe3',300:'#d2dfd5',400:'#c2cec5',500:'#b8c7bd',600:'#718477',700:'#424e47',800:'#39443f',900:'#303a37',950:'#26332c' },
      cyan: { 50:'#edf9f2',100:'#ddf2e5',200:'#c8e7d5',300:'#b8e5cd',400:'#abe2ce',500:'#87c7ac',600:'#316c54',700:'#285c46',800:'#214e3b',900:'#193c2b',950:'#142f22' }
    }
  } },
  plugins: []
};

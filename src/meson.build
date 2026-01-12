pkgdatadir = get_option('prefix') / get_option('datadir') / meson.project_name()
moduledir = pkgdatadir / 'japanesestudy'
gnome = import('gnome')

gnome.compile_resources('japanesestudy',
  'japanesestudy.gresource.xml',
  gresource_bundle: true,
  install: true,
  install_dir: pkgdatadir,
)

python = import('python')

conf = configuration_data()
conf.set('PYTHON', python.find_installation('python3').full_path())
conf.set('VERSION', meson.project_version())
conf.set('localedir', get_option('prefix') / get_option('localedir'))
conf.set('pkgdatadir', pkgdatadir)

configure_file(
  input: 'japanesestudy.in',
  output: 'japanesestudy',
  configuration: conf,
  install: true,
  install_dir: get_option('bindir'),
  install_mode: 'r-xr-xr-x'
)

japanesestudy_sources = [
  '__init__.py',
  'main.py',
  'window.py',
  'views/__init__.py',
  'views/study_view.py',
  'views/quiz_view.py',
  'views/kanji_quiz_view.py',
  'services/__init__.py',
  'services/data_loader.py',
  'services/quiz_engine.py',
  'services/word_loader.py',
  'services/kanji_quiz_engine.py',
  'models/__init__.py',
  'models/audio_manager.py',
  'models/character.py',
  'models/word.py',
  'data/__init__.py',
  'data/kanji_similarity.py',
]

install_data(japanesestudy_sources, install_dir: moduledir, preserve_path: true)

# Install audio files
install_subdir('audio', install_dir: pkgdatadir)

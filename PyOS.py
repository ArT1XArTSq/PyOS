import datetime
import json
import os
import platform
import random
import shutil
import tkinter as tk
import sys

if getattr(sys, 'frozen', False):
  BASE_DIR = os.path.dirname(sys.executable)
else:
  BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERDATA_DIR = os.path.abspath(os.path.join(BASE_DIR, 'userdata'))
SETTINGS_FILE = os.path.join(BASE_DIR, 'settings.json')
os.makedirs(USERDATA_DIR, exist_ok=True)

DEFAULT_SETTINGS = {
    'username': 'User',
    'color': '#00FF00',
    'color_name': 'green',
    'font_size': 14,
    'boot_animation': True,
}


def load_settings():
  if os.path.exists(SETTINGS_FILE):
    try:
      with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
        merged = DEFAULT_SETTINGS.copy()
        merged.update(json.load(f))
        return merged
    except Exception:
      pass
  return DEFAULT_SETTINGS.copy()


def save_settings():
  try:
    with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
      json.dump(settings, f, ensure_ascii=False, indent=2)
  except Exception:
    pass


settings = load_settings()
current_dir = USERDATA_DIR
mode = 'normal'
calc_step = 0
num1 = 0.0
operation = ''
temp_filename = ''
secret_number = 0
guess_attempts = 0
matrix_running = False


def set_os_icon(window):
  art = [
      'GGGGGGGGGGGGGGGG',
      'G..............G',
      'G..............G',
      'G..GG..........G',
      'G...GG.........G',
      'G....GG........G',
      'G.....GG.......G',
      'G....GG........G',
      'G...GG.........G',
      'G..GG..........G',
      'G.......GGGGGG.G',
      'G.......GGGGGG.G',
      'G..............G',
      'G..............G',
      'G..............G',
      'GGGGGGGGGGGGGGGG',
  ]
  icon = tk.PhotoImage(width=16, height=16)
  for y, row in enumerate(art):
    for x, ch in enumerate(row):
      icon.put('#00FF00' if ch == 'G' else '#000000', (x, y))
  icon = icon.zoom(2, 2)
  window.iconphoto(True, icon)
  window._os_icon = icon


def get_safe_path(user_path):
  full_path = os.path.abspath(os.path.join(current_dir, user_path))
  return full_path if full_path.startswith(USERDATA_DIR) else None


def apply_visual_settings():
  hex_color = settings['color']
  f_size = settings['font_size']
  output.config(fg=hex_color, font=('Consolas', f_size))
  prompt_label.config(fg=hex_color, font=('Consolas', f_size))
  entry.config(
      fg=hex_color, insertbackground=hex_color, font=('Consolas', f_size)
  )
  update_prompt()


def update_prompt():
  rel = os.path.relpath(current_dir, USERDATA_DIR)
  user = settings['username']
  prefix = 'PyOS' if user == 'User' else f'{user}@PyOS'
  prompt_label.config(text=f'{prefix}>' if rel == '.' else f'{prefix}\\{rel}>')
def show_settings_menu():
  boot_state = 'Включена' if settings['boot_animation'] else 'Выключена'
  print_output(
      '--- Настройки PyOS ---\n'
      f"  1. Имя пользователя:   {settings['username']}\n"
      f"  2. Цвет текста:        {settings['color_name']}\n"
      f"  3. Размер шрифта:      {settings['font_size']}\n"
      f'  4. Анимация загрузки:  {boot_state}\n'
      '  5. Сбросить настройки по умолчанию\n'
      '  0. Выйти из настроек\n'
      'Введите номер пункта (0-5):'
  )


def process_command(event=None):
  global mode, calc_step, num1, operation, temp_filename, current_dir
  global secret_number, guess_attempts, settings, matrix_running

  if mode == 'matrix':
    matrix_running = False
    mode = 'normal'
    entry.delete(0, tk.END)
    output.config(state='normal')
    output.delete(1.0, tk.END)
    output.config(state='disabled')
    print_output('Выход из режима Матрицы.\n')
    return

  raw_input = entry.get().strip()
  cmd = raw_input.lower()
  entry.delete(0, tk.END)
  if raw_input == '':
    return

  current_prompt = prompt_label.cget('text')

  if mode == 'settings_menu':
    print_output(f'> {raw_input}')
    if cmd in ('0', 'cancel', 'exit'):
      mode = 'normal'
      print_output('Настройки закрыты.\n')
    elif cmd == '1':
      mode = 'settings_name'
      print_output('Введите новое имя пользователя (от 1 до 15 символов):')
    elif cmd == '2':
      mode = 'settings_color'
      print_output('Выберите цвет (green, amber, cyan, red, white):')
    elif cmd == '3':
      mode = 'settings_font'
      print_output('Введите размер шрифта (число от 10 до 24):')
    elif cmd == '4':
      settings['boot_animation'] = not settings['boot_animation']
      save_settings()
      state_txt = 'включена' if settings['boot_animation'] else 'выключена'
      print_output(f'Анимация загрузки теперь {state_txt}.\n')
      show_settings_menu()
    elif cmd == '5':
      settings = DEFAULT_SETTINGS.copy()
      save_settings()
      apply_visual_settings()
      print_output('Настройки сброшены по умолчанию!\n')
      show_settings_menu()
    else:
      print_output('Ошибка: введите цифру от 0 до 5:')
    return

  if mode == 'settings_name':
    print_output(f'> {raw_input}')
    if cmd == 'cancel':
      mode = 'settings_menu'
      show_settings_menu()
      return
    if 1 <= len(raw_input) <= 15 and ' ' not in raw_input:
      settings['username'] = raw_input
      save_settings()
      apply_visual_settings()
      print_output(f'Имя пользователя изменено на {raw_input}!\n')
      mode = 'settings_menu'
      show_settings_menu()
    else:
      print_output('Ошибка: имя должно быть без пробелов (1-15 символов):')
    return

  if mode == 'settings_color':
    print_output(f'> {raw_input}')
    if cmd == 'cancel':
      mode = 'settings_menu'
      show_settings_menu()
      return
    themes = {
        'green': '#00FF00',
        'amber': '#FFB000',
        'yellow': '#FFFF00',
        'cyan': '#00FFFF',
        'blue': '#3399FF',
        'red': '#FF3333',
        'white': '#FFFFFF',
    }
    if cmd in themes:
      settings['color'] = themes[cmd]
      settings['color_name'] = cmd
      save_settings()
      apply_visual_settings()
      print_output(f'Цвет изменён на {cmd}!\n')
      mode = 'settings_menu'
      show_settings_menu()
    else:
      print_output('Доступные цвета: green, amber, cyan, red, white:')
    return

  if mode == 'settings_font':
    print_output(f'> {raw_input}')
    if cmd == 'cancel':
      mode = 'settings_menu'
      show_settings_menu()
      return
    try:
      size = int(raw_input)
      if 10 <= size <= 24:
        settings['font_size'] = size
        save_settings()
        apply_visual_settings()
        print_output(f'Размер шрифта изменён на {size}!\n')
        mode = 'settings_menu'
        show_settings_menu()
      else:
        print_output('Введите число от 10 до 24:')
    except ValueError:
      print_output('Ошибка: введите целое число от 10 до 24:')
    return
  if mode == 'calc':
    print_output(f'> {raw_input}')
    if cmd == 'cancel':
      mode = 'normal'
      print_output('Калькулятор закрыт.\n')
      return
    if calc_step == 1:
      try:
        num1 = float(raw_input.replace(',', '.'))
        calc_step = 2
        print_output('Выберите действие (+, -, *, /):')
      except ValueError:
        print_output("Ошибка: введите число (или 'cancel' для выхода):")
    elif calc_step == 2:
      if raw_input in ('+', '-', '*', '/'):
        operation = raw_input
        calc_step = 3
        print_output('Введите второе число:')
      else:
        print_output('Ошибка: введите +, -, * или /:')
    elif calc_step == 3:
      try:
        num2 = float(raw_input.replace(',', '.'))
        if operation == '+':
          res = num1 + num2
        elif operation == '-':
          res = num1 - num2
        elif operation == '*':
          res = num1 * num2
        elif operation == '/':
          if num2 == 0:
            print_output('Ошибка: деление на ноль невозможно!\n')
            mode = 'normal'
            return
          res = num1 / num2
        if res.is_integer():
          res = int(res)
        print_output(f'Результат: {res}\n')
        mode = 'normal'
      except ValueError:
        print_output("Ошибка: введите число (или 'cancel' для выхода):")
    return

  if mode == 'guess':
    print_output(f'> {raw_input}')
    if cmd == 'cancel':
      mode = 'normal'
      print_output(f'Игра прервана. Загаданное число было: {secret_number}\n')
      return
    try:
      guess = int(raw_input)
      guess_attempts += 1
      if guess < secret_number:
        print_output('Моё число БОЛЬШЕ. Попробуй ещё:')
      elif guess > secret_number:
        print_output('Моё число МЕНЬШЕ. Попробуй ещё:')
      else:
        print_output(
            f'Победа! Ты угадал число {secret_number} за {guess_attempts}'
            ' попыток!\n'
        )
        mode = 'normal'
    except ValueError:
      print_output("Введи целое число от 1 до 100 (или 'cancel' для выхода):")
    return

  if mode == 'mkdir':
    print_output(f'> {raw_input}')
    if cmd == 'cancel':
      mode = 'normal'
      print_output('Создание папки отменено.\n')
      return
    target_path = get_safe_path(raw_input)
    if not target_path:
      print_output('Ошибка: недопустимое имя или путь папки.\n')
    else:
      try:
        os.makedirs(target_path, exist_ok=True)
        print_output(f"Папка '{raw_input}' успешно создана!\n")
      except Exception as e:
        print_output(f'Ошибка при создании папки: {e}\n')
    mode = 'normal'
    return

  if mode == 'mkfile_name':
    print_output(f'> {raw_input}')
    if cmd == 'cancel':
      mode = 'normal'
      print_output('Создание файла отменено.\n')
      return
    filename = raw_input if raw_input.endswith('.txt') else raw_input + '.txt'
    target_path = get_safe_path(filename)
    if not target_path:
      print_output('Ошибка: недопустимое имя файла.\n')
      mode = 'normal'
      return
    temp_filename = target_path
    mode = 'mkfile_text'
    print_output(f'Введите текст для файла {os.path.basename(filename)}:')
    return

  if mode == 'mkfile_text':
    print_output(f'> {raw_input}')
    if cmd == 'cancel':
      mode = 'normal'
      print_output('Создание файла отменено.\n')
      return
    try:
      os.makedirs(os.path.dirname(temp_filename), exist_ok=True)
      with open(temp_filename, 'w', encoding='utf-8') as f:
        f.write(raw_input)
      print_output(f"Файл '{os.path.basename(temp_filename)}' сохранён!\n")
    except Exception as e:
      print_output(f'Ошибка при сохранении файла: {e}\n')
    mode = 'normal'
    return

  if mode == 'edit_text':
    print_output(f'> {raw_input}')
    if cmd == 'cancel':
      mode = 'normal'
      print_output('Редактирование отменено.\n')
      return
    try:
      with open(temp_filename, 'a', encoding='utf-8') as f:
        f.write('\n' + raw_input)
      print_output(
          f"Новая строка добавлена в '{os.path.basename(temp_filename)}'!\n"
      )
    except Exception as e:
      print_output(f'Ошибка при изменении файла: {e}\n')
    mode = 'normal'
    return
  print_output(f'{current_prompt} {raw_input}')

  if cmd == 'help':
    print_output(
        'Доступные команды (по алфавиту):\n'
        '  about                   — о системе\n'
        '  adddir                  — создать папку\n'
        '  addfile                 — создать текстовый файл (.txt)\n'
        '  calc                    — калькулятор\n'
        '  cd <папка>              — зайти в папку (cd .. — назад)\n'
        '  clear                   — очистить экран\n'
        '  color <цвет>            — сменить цвет (green, amber, cyan, red,'
        ' white)\n'
        '  copy <из> <в>           — скопировать файл\n'
        '  date                    — сегодняшняя дата\n'
        '  del <имя>               — удалить папку или файл\n'
        '  dir                     — показать папки и файлы\n'
        '  echo <текст>            — вывести текст на экран\n'
        '  edit <файл>             — дописать строку в конец файла\n'
        '  exit                    — выход\n'
        '  find <текст>            — поиск текста в файлах текущей папки\n'
        '  guess                   — игра «Угадай число»\n'
        '  help                    — список команд\n'
        '  matrix                  — запустить эффект Матрицы\n'
        '  read <файл>             — прочитать текстовый файл\n'
        '  reboot                  — перезагрузить систему\n'
        '  rename <старое> <новое> — переименовать папку или файл\n'
        '  settings                — настройки системы\n'
        '  sysinfo                 — информация о системе\n'
        '  time                    — текущее время\n'
        '  tree                    — дерево всех папок и файлов\n'
    )

  elif cmd == 'settings':
    mode = 'settings_menu'
    show_settings_menu()

  elif cmd == 'dir':
    items = os.listdir(current_dir)
    rel = os.path.relpath(current_dir, USERDATA_DIR)
    folder_name = 'userdata' if rel == '.' else f'userdata\\{rel}'
    if not items:
      print_output(f'Папка {folder_name} пуста.\n')
    else:
      print_output(f'Содержимое {folder_name}:')
      for item in items:
        item_path = os.path.join(current_dir, item)
        tag = '[ПАПКА]' if os.path.isdir(item_path) else '[ФАЙЛ] '
        print_output(f'  {tag} {item}')
      print_output('')

  elif cmd == 'tree':
    print_output('userdata/')
    for root_p, dirs, files in os.walk(USERDATA_DIR):
      rel = os.path.relpath(root_p, USERDATA_DIR)
      level = 0 if rel == '.' else rel.count(os.sep) + 1
      indent = '  ' * level
      if rel != '.':
        print_output(f'{indent}├── [{os.path.basename(root_p)}]')
      sub_indent = '  ' * (level + 1)
      for f in files:
        print_output(f'{sub_indent}└── {f}')
    print_output('')

  elif cmd == 'cd' or cmd.startswith('cd '):
    folder_arg = raw_input[3:].strip() if len(raw_input) > 2 else ''
    if folder_arg == '' or folder_arg == '/':
      current_dir = USERDATA_DIR
      update_prompt()
      print_output('Переход в корневую папку userdata.\n')
    else:
      target_path = get_safe_path(folder_arg)
      if not target_path:
        print_output('Ошибка: нельзя выйти за пределы userdata.\n')
      elif os.path.isdir(target_path):
        current_dir = target_path
        update_prompt()
        print_output('')
      else:
        print_output(f"Папка '{folder_arg}' не найдена.\n")

  elif cmd == 'adddir':
    mode = 'mkdir'
    print_output("Введите название новой папки (или 'cancel' для отмены):")

  elif cmd == 'addfile':
    mode = 'mkfile_name'
    print_output("Введите имя текстового файла (или 'cancel' для отмены):")

  elif cmd.startswith('read '):
    filename = raw_input[5:].strip()
    if not filename.endswith('.txt'):
      filename += '.txt'
    target_path = get_safe_path(filename)
    if target_path and os.path.isfile(target_path):
      with open(target_path, 'r', encoding='utf-8') as f:
        content = f.read()
      print_output(f'--- Содержимое {filename} ---\n{content}\n')
    else:
      print_output(f"Файл '{filename}' не найден.\n")

  elif cmd.startswith('edit '):
    filename = raw_input[5:].strip()
    if not filename:
      print_output('Укажите имя файла: edit <файл>\n')
      return
    if not filename.endswith('.txt'):
      filename += '.txt'
    target_path = get_safe_path(filename)
    if target_path and os.path.isfile(target_path):
      temp_filename = target_path
      mode = 'edit_text'
      print_output(
          f"Введите строку для добавления в '{os.path.basename(target_path)}'"
          " (или 'cancel'):"
      )
    else:
      print_output(f"Файл '{filename}' не найден.\n")

  elif cmd.startswith('copy '):
    parts = raw_input[5:].strip().split()
    if len(parts) != 2:
      print_output('Формат: copy <исходный_файл> <копия>\n')
      return
    src_name = parts if parts.endswith('.txt') else parts + '.txt'
    dst_name = parts if parts.endswith('.txt') else parts + '.txt'
    src_path = get_safe_path(src_name)
    dst_path = get_safe_path(dst_name)
    if not src_path or not os.path.isfile(src_path):
      print_output(f"Файл '{src_name}' не найден.\n")
    elif not dst_path:
      print_output('Ошибка: недопустимое имя копии.\n')
    else:
      shutil.copy2(src_path, dst_path)
      print_output(f"Файл скопирован: '{src_name}' -> '{dst_name}'\n")

  elif cmd.startswith('find '):
    query = raw_input[5:].strip().lower()
    if not query:
      print_output('Укажите текст для поиска: find <слово>\n')
      return
    found = []
    for item in os.listdir(current_dir):
      item_path = os.path.join(current_dir, item)
      if os.path.isfile(item_path) and item.endswith('.txt'):
        with open(item_path, 'r', encoding='utf-8') as f:
          if query in f.read().lower():
            found.append(item)
    if found:
      print_output(f"Найдено в файлах: {', '.join(found)}\n")
    else:
      print_output(f"Текст '{query}' не найден в файлах текущей папки.\n")

  elif cmd.startswith('rename '):
    parts = raw_input[7:].strip().split()
    if len(parts) != 2:
      print_output('Формат: rename <старое_имя> <новое_имя>\n')
      return
    old_name, new_name = parts, parts
    old_path = get_safe_path(old_name)
    is_txt = False
    if (
        old_path
        and not os.path.exists(old_path)
        and not old_name.endswith('.txt')
    ):
      txt_path = get_safe_path(old_name + '.txt')
      if txt_path and os.path.exists(txt_path):
        old_path = txt_path
        is_txt = True
    if not old_path or not os.path.exists(old_path):
      print_output(f"Папка или файл '{old_name}' не найдены.\n")
      return
    if is_txt and not new_name.endswith('.txt'):
      new_name += '.txt'
    new_path = get_safe_path(new_name)
    if not new_path or old_path == USERDATA_DIR:
      print_output('Ошибка: недопустимое новое имя.\n')
    elif os.path.exists(new_path):
      print_output(f"Ошибка: объект '{new_name}' уже существует.\n")
    else:
      try:
        os.rename(old_path, new_path)
        print_output(
            f"Переименовано: '{os.path.basename(old_path)}' ->"
            f" '{os.path.basename(new_path)}'\n"
        )
      except Exception as e:
        print_output(f'Ошибка при переименовании: {e}\n')

  elif cmd.startswith('del '):
    name = raw_input[4:].strip()
    if not name:
      print_output('Укажите имя папки или файла: del <имя>\n')
      return
    target_path = get_safe_path(name)
    if (
        target_path
        and not os.path.exists(target_path)
        and not name.endswith('.txt')
    ):
      txt_path = get_safe_path(name + '.txt')
      if txt_path and os.path.exists(txt_path):
        target_path = txt_path
    if not target_path or target_path == USERDATA_DIR:
      print_output('Ошибка: недопустимый объект для удаления.\n')
    elif os.path.exists(target_path):
      try:
        if os.path.isdir(target_path):
          shutil.rmtree(target_path)
          print_output(f"Папка '{os.path.basename(target_path)}' удалена.\n")
        else:
          os.remove(target_path)
          print_output(f"Файл '{os.path.basename(target_path)}' удалён.\n")
      except Exception as e:
        print_output(f'Ошибка при удалении: {e}\n')
    else:
      print_output(f"Папка или файл '{name}' не найдены.\n")
  elif cmd == 'matrix':
    mode = 'matrix'
    matrix_running = True
    output.config(state='normal')
    output.delete(1.0, tk.END)
    output.config(state='disabled')
    run_matrix()

  elif cmd == 'time':
    now = datetime.datetime.now().strftime('%H:%M:%S')
    print_output(f'Текущее время: {now}\n')

  elif cmd == 'date':
    today = datetime.datetime.now().strftime('%d.%m.%Y')
    print_output(f'Сегодняшняя дата: {today}\n')

  elif cmd == 'sysinfo':
    total_dirs = 0
    total_files = 0
    for _, dirs, files in os.walk(USERDATA_DIR):
      total_dirs += len(dirs)
      total_files += len(files)
    print_output(
        '--- Информация о системе ---\n'
        '  Система:      PyOS v1.1\n'
        f"  Пользователь: {settings['username']}\n"
        f'  Платформа:    {platform.system()} {platform.release()}\n'
        f'  Python:       {platform.python_version()}\n'
        f'  Хранилище:    {total_dirs} папок, {total_files} файлов в userdata\n'
    )

  elif cmd == 'color' or cmd.startswith('color '):
    themes = {
        'green': '#00FF00',
        'amber': '#FFB000',
        'yellow': '#FFFF00',
        'cyan': '#00FFFF',
        'blue': '#3399FF',
        'red': '#FF3333',
        'white': '#FFFFFF',
    }
    choice = cmd[6:].strip() if len(cmd) > 5 else ''
    if choice in themes:
      settings['color'] = themes[choice]
      settings['color_name'] = choice
      save_settings()
      apply_visual_settings()
      print_output(f'Цвет терминала изменён на {choice}.\n')
    else:
      print_output(
          'Доступные цвета: green, amber, cyan, red, white\n'
          'Пример: color cyan\n'
      )

  elif cmd.startswith('echo '):
    print_output(f'{raw_input[5:]}\n')

  elif cmd == 'guess':
    mode = 'guess'
    secret_number = random.randint(1, 100)
    guess_attempts = 0
    print_output(
        "--- Игра «Угадай число» (введите 'cancel' для выхода) ---\n"
        'Я загадал число от 1 до 100. Введите ваш вариант:'
    )

  elif cmd == 'calc':
    mode = 'calc'
    calc_step = 1
    print_output(
        "--- Калькулятор (введите 'cancel' для отмены) ---\nВведите первое"
        ' число:'
    )

  elif cmd == 'reboot':
    reboot_system()

  elif cmd == 'about':
    print_output('PyOS v1.1 — операционная система на Python\n')

  elif cmd == 'clear':
    output.config(state='normal')
    output.delete(1.0, tk.END)
    output.config(state='disabled')

  elif cmd == 'exit':
    root.destroy()

  else:
    print_output(
        f"Ошибка: команда '{raw_input}' не найдена. Введите 'help'.\n"
    )


def print_output(text):
  output.config(state='normal')
  output.insert(tk.END, text + '\n')
  output.see(tk.END)
  output.config(state='disabled')


def run_matrix():
  if not matrix_running:
    return
  chars = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ@#$%&*'
  line = ''.join(
      random.choice(chars) if random.random() < 0.25 else ' '
      for _ in range(135)
  )
  output.config(state='normal')
  output.insert('1.0', line + '\n')
  if int(output.index('end-1c').split('.')) > 35:
    output.delete('35.0', tk.END)
  output.insert(tk.END, '\n[ Нажмите Enter в строке ввода, чтобы выйти ]')
  output.delete('end-2l', 'end-1l')
  output.config(state='disabled')
  root.after(60, run_matrix)


def reboot_system():
  global current_dir, mode, calc_step, num1, operation, temp_filename, matrix_running
  matrix_running = False
  current_dir = USERDATA_DIR
  mode = 'normal'
  calc_step = 0
  num1 = 0.0
  operation = ''
  temp_filename = ''
  update_prompt()
  entry.delete(0, tk.END)
  entry.config(state='disabled')
  print_output('Перезагрузка системы PyOS...')
  root.after(700, start_fresh_boot)


def start_fresh_boot():
  output.config(state='normal')
  output.delete(1.0, tk.END)
  output.config(state='disabled')
  if settings['boot_animation']:
    run_boot_animation(0)
  else:
    finish_boot()


def finish_boot():
  output.config(state='normal')
  output.delete(1.0, tk.END)
  output.config(state='disabled')
  entry.config(state='normal')
  entry.focus()
  print_output(f"Добро пожаловать в PyOS v1.1, {settings['username']}!")
  print_output("Введите 'help', чтобы увидеть список команд.\n")


def run_boot_animation(step=0):
  logo_lines = [
      '  ██████╗ ██╗   ██╗ ██████╗ ███████╗',
      '  ██╔══██╗╚██╗ ██╔╝██╔═══██╗██╔════╝',
      '  ██████╔╝ ╚████╔╝ ██║   ██║███████╗',
      '  ██╔═══╝   ╚██╔╝  ██║   ██║╚════██║',
      '  ██║        ██║   ╚██████╔╝███████║',
      '  ╚═╝        ╚═╝    ╚═════╝ ╚══════╝',
      '  ==================================',
      '       PYTHON OPERATING SYSTEM      ',
      '',
  ]
  boot_logs = [
      '[ OK ] Инициализация ядра PyOS v1.1...',
      '[ OK ] Загрузка профиля пользователя и settings.json...',
      '[ OK ] Подключение файловой системы userdata...',
      '[ OK ] Запуск графической консоли...',
      '',
  ]
  if step < len(logo_lines):
    print_output(logo_lines[step])
    root.after(70, run_boot_animation, step + 1)
  elif step < len(logo_lines) + len(boot_logs):
    print_output(boot_logs[step - len(logo_lines)])
    root.after(220, run_boot_animation, step + 1)
  elif step <= len(logo_lines) + len(boot_logs) + 10:
    progress = step - (len(logo_lines) + len(boot_logs))
    bar = '█' * (progress * 2) + '░' * ((10 - progress) * 2)
    percent = progress * 10
    output.config(state='normal')
    if progress > 0:
      output.delete('end-2l', 'end-1l')
    output.insert(tk.END, f'  Загрузка системы: [{bar}] {percent}%\n')
    output.see(tk.END)
    output.config(state='disabled')
    root.after(90, run_boot_animation, step + 1)
  else:
    finish_boot()


root = tk.Tk()
root.title('PyOS')
root.geometry('2000x800')
root.configure(bg='black')
set_os_icon(root)

output = tk.Text(
    root,
    bg='black',
    fg=settings['color'],
    font=('Consolas', settings['font_size']),
    borderwidth=0,
    highlightthickness=0,
    state='disabled',
)
output.pack(fill=tk.BOTH, expand=True, padx=15, pady=(15, 5))

separator = tk.Frame(root, bg='white', height=1)
separator.pack(fill=tk.X, padx=15, pady=(0, 8))

input_frame = tk.Frame(root, bg='black')
input_frame.pack(fill=tk.X, padx=15, pady=(0, 15))

prompt_label = tk.Label(
    input_frame,
    text='PyOS>',
    bg='black',
    fg=settings['color'],
    font=('Consolas', settings['font_size']),
)
prompt_label.pack(side=tk.LEFT)

entry = tk.Entry(
    input_frame,
    bg='black',
    fg=settings['color'],
    insertbackground=settings['color'],
    font=('Consolas', settings['font_size']),
    borderwidth=0,
    highlightthickness=0,
    state='disabled',
)
entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
entry.bind('<Return>', process_command)

apply_visual_settings()
if settings['boot_animation']:
  run_boot_animation()
else:
  finish_boot()

root.mainloop()

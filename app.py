from collections import deque
import heapq
import time
import streamlit as st

st.set_page_config(
    page_title='AI Secure Packet Routing', page_icon='🌐', layout='centered'
)

st.title('🌐 محاكي توجيه حزم البيانات بالذكاء الاصطناعي')
st.markdown('تطبيق عملي لخوارزميات **BFS, DFS, Hill Climbing, A*** في الشبكات')

# 1. إعدادات الاختيار قبل التشغيل
col_set1, col_set2 = st.columns(2)
with col_set1:
  algo = st.selectbox(
      '1️⃣ اختر الخوارزمية:', ['BFS', 'DFS', 'Hill Climbing', 'A* (A-Star)']
  )
with col_set2:
  map_type = st.selectbox(
      '2️⃣ اختر خريطة الشبكة:',
      ['شبكة عادية (تنجح كل الخوارزميات)', 'مصيدة حرف U (تُظهر فشل Hill Climbing)'],
  )

speed = st.slider(
    '⏱️ سرعة الحركة البصرية (ثانية لكل خطوة):',
    min_value=0.1,
    max_value=1.0,
    value=0.35,
    step=0.05,
)

# تعريف المصفوفة 5x5 (0 = مسار آمن، 1 = جدار ناري)
if 'عادية' in map_type:
  grid = [
      [0, 0, 0, 1, 0],
      [0, 1, 0, 1, 0],
      [0, 1, 0, 0, 0],
      [0, 0, 1, 1, 0],
      [1, 0, 0, 0, 0],
  ]
else:
  grid = [
      [0, 0, 0, 0, 0],
      [1, 0, 0, 1, 0],
      [0, 0, 0, 1, 0],
      [0, 1, 1, 1, 0],
      [0, 0, 0, 0, 0],
  ]
START = (0, 0)
GOAL = (4, 4)
ROWS, COLS = 5, 5


# دالة التخمين (Manhattan Distance)
def heuristic(node, goal):
  return abs(node[0] - goal[0]) + abs(node[1] - goal[1])


def get_neighbors(pos):
  r, c = pos
  directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
  neighbors = []
  for dr, dc in directions:
    nr, nc = r + dr, c + dc
    if 0 <= nr < ROWS and 0 <= nc < COLS and grid[nr][nc] == 0:
      neighbors.append((nr, nc))
  return neighbors


# 2. الخوارزميات مع تسجيل خطوات الاختبار خطوة بخطوة للعرض البصري
def run_bfs():
  queue = deque([(START, [START])])
  visited = {START}
  steps_history = []  # لتخزين كل خطوة اختبار
  while queue:
    curr, path = queue.popleft()
    steps_history.append((curr, set(visited), list(path)))
    if curr == GOAL:
      return path, visited, steps_history, 'وصلت الحزمة بنجاح ✅'
    for nxt in get_neighbors(curr):
      if nxt not in visited:
        visited.add(nxt)
        queue.append((nxt, path + [nxt]))
  return [], visited, steps_history, 'فشل الوصول ❌'


def run_dfs():
  stack = [(START, [START])]
  visited = set()
  steps_history = []
  while stack:
    curr, path = stack.pop()
    if curr in visited:
      continue
    visited.add(curr)
    steps_history.append((curr, set(visited), list(path)))
    if curr == GOAL:
      return path, visited, steps_history, 'وصلت الحزمة بنجاح ✅'
    for nxt in get_neighbors(curr):
      if nxt not in visited:
        stack.append((nxt, path + [nxt]))
  return [], visited, steps_history, 'فشل الوصول ❌'


def run_hill_climbing():
  curr = START
  path = [curr]
  visited = {curr}
  steps_history = [(curr, set(visited), list(path))]
  while curr != GOAL:
    neighbors = [n for n in get_neighbors(curr) if n not in visited]
    if not neighbors:
      return path, visited, steps_history, 'عَلِقت الحزمة في Local Minimum ❌'
    best_next = min(neighbors, key=lambda n: heuristic(n, GOAL))
    if heuristic(best_next, GOAL) >= heuristic(curr, GOAL):
      return path, visited, steps_history, 'عَلِقت الحزمة في Local Minimum ❌'
    curr = best_next
    visited.add(curr)
    path.append(curr)
    steps_history.append((curr, set(visited), list(path)))
  return path, visited, steps_history, 'وصلت الحزمة بنجاح ✅'


def run_astar():
  pq = [(heuristic(START, GOAL), 0, START, [START])]
  visited = set()
  steps_history = []
  while pq:
    f, g, curr, path = heapq.heappop(pq)
    if curr in visited:
      continue
    visited.add(curr)
    steps_history.append((curr, set(visited), list(path)))
    if curr == GOAL:
      return path, visited, steps_history, 'وصلت الحزمة بنجاح ✅'
    for nxt in get_neighbors(curr):
      if nxt not in visited:
        new_g = g + 1
        new_f = new_g + heuristic(nxt, GOAL)
        heapq.heappush(pq, (new_f, new_g, nxt, path + [nxt]))
  return [], visited, steps_history, 'فشل الوصول ❌'


# دالة رسم الشبكة بشكل جمالي متحرك
def draw_grid_html(current_node=None, visited=set(), final_path=[]):
  html = """
    <style>
    .net-table { border-collapse: collapse; margin: 15px auto; width: 100%; max-width: 520px; text-align: center; font-family: sans-serif; }
    .net-table td { width: 20%; height: 75px; border: 2px solid #cbd5e1; border-radius: 8px; font-weight: bold; font-size: 14px; transition: all 0.2s; }
    </style>
    <table class="net-table">
    """
  for r in range(ROWS):
    html += '<tr>'
    for c in range(COLS):
      pos = (r, c)
      bg = '#f8fafc'
      color = '#1e293b'
      label = f'⬜<br><span style="font-size:11px;color:#64748b">({r},{c})</span>'

      if grid[r][c] == 1:
        bg = '#fee2e2'
        color = '#991b1b'
        label = '🛡️<br>جدار ناري'
      elif pos == current_node and pos != GOAL:
        bg = '#fde047'
        color = '#854d0e'
        label = '📦<br>تختبر هنا'
      elif pos == START:
        bg = '#dbeafe'
        color = '#1e40af'
        label = '💻<br>المرسل'
      elif pos == GOAL:
        bg = '#dcfce7' if pos in final_path else '#e0e7ff'
        color = '#166534'
        label = '🎯<br>السيرفر'
      elif pos in final_path:
        bg = '#86efac'
        color = '#14532d'
        label = '🟩<br>المسار'
      elif pos in visited:
        bg = '#fef08a'
        color = '#713f12'
        label = '🔍<br>فُحص'

      html += (
          f'<td style="background-color:{bg}; color:{color};">{label}</td>'
      )
    html += '</tr>'
  html += '</table>'
  return html


# مكان العرض الثابت للشبكة
grid_placeholder = st.empty()
status_placeholder = st.empty()

# عرض الشبكة الابتدائية قبل الضغط على Start
grid_placeholder.markdown(draw_grid_html(), unsafe_allow_html=True)

# 3. زر التشغيل (Start)
if st.button('▶️ ابدأ المحاكاة (Start)', type='primary', use_container_width=True):
  if algo == 'BFS':
    final_path, visited, history, status = run_bfs()
  elif algo == 'DFS':
    final_path, visited, history, status = run_dfs()
  elif algo == 'Hill Climbing':
    final_path, visited, history, status = run_hill_climbing()
  else:
    final_path, visited, history, status = run_astar()

  # تشغيل الحركة البصرية خطوة بخطوة
  for step_idx, (curr, vis_so_far, curr_path) in enumerate(history, start=1):
    status_placeholder.info(
        f'🔄 الخطوة {step_idx}: الحزمة تختبر العقدة **{curr}** | المسافة المتبقية'
        f' للهدف (Heuristic) = **{heuristic(curr, GOAL)}**'
    )
    grid_placeholder.markdown(
        draw_grid_html(
            current_node=curr, visited=vis_so_far, final_path=curr_path
        ),
        unsafe_allow_html=True,
    )
    time.sleep(speed)

  # العرض النهائي بعد الوصول أو التوقف
  if 'بنجاح' in status:
    status_placeholder.success(
        f'🎉 **{status}** باستخدام **{algo}** | طول المسار النهائي:'
        f' **{len(final_path)-1} قفزات** | إجمالي العقد المختبرة:'
        f' **{len(history)} عقدة**'
    )
    grid_placeholder.markdown(
        draw_grid_html(
            current_node=None, visited=visited, final_path=final_path
        ),
        unsafe_allow_html=True,
    )
  else:
    status_placeholder.error(
        f'⚠️ **{status}** باستخدام **{algo}** | توقفت الحزمة بعد اختبار'
        f' **{len(history)} عقدة**'
    )
    grid_placeholder.markdown(
        draw_grid_html(current_node=history[-1][0], visited=visited, final_path=[]),
        unsafe_allow_html=True,
    )
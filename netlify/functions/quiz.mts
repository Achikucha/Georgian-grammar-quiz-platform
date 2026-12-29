// Serves the routes of app.py on Netlify, which can't run Python. It renders the
// same templates/ with Nunjucks (Jinja-compatible) and uses the questions exported
// by build_netlify.py. Keep the logic here in step with app.py.
import nunjucks from 'nunjucks'
import data from '../../build/quiz-data.json'

type Question = {
  id: number
  category: string
  question: string
  answer: string
  wrong: string[]
  explanation: string
}
type StoredQuestion = { id: number; order: number[] }
type Session = { category: string; length: number; quiz: StoredQuestion[] }

const LENGTHS = [10, 20, 30]
const DEFAULT_LENGTH = LENGTHS[0]
const OPTION_LETTERS = [...'აბგდ']
const COOKIE = 'quiz_session'

const questions: Question[] = data.questions
const categories: string[] = data.categories
const templates: Record<string, string> = data.templates
const byId = new Map(questions.map((q) => [q.id, q]))

const ROUTES: Record<string, string> = { index: '/', quiz: '/quiz', result: '/result' }

function createEnvironment() {
  nunjucks.installJinjaCompat()
  const TemplateLoader = nunjucks.Loader.extend({
    getSource: (name: string) =>
      name in templates ? { src: templates[name], path: name, noCache: false } : null,
  })
  const env = new nunjucks.Environment(new TemplateLoader(), { autoescape: true })
  env.addTest('none', (value: unknown) => value === null || value === undefined)
  env.addGlobal('letters', OPTION_LETTERS)
  env.addGlobal('url_for', (endpoint: string, args?: { filename: string }) =>
    endpoint === 'static' ? `/static/${args!.filename}` : ROUTES[endpoint],
  )
  return env
}

const env = createEnvironment()

const poolFor = (category: string) =>
  questions.filter((q) => !category || q.category === category)

function sample<T>(items: T[], count: number): T[] {
  const pool = [...items]
  for (let i = 0; i < count; i++) {
    const j = i + Math.floor(Math.random() * (pool.length - i))
    ;[pool[i], pool[j]] = [pool[j], pool[i]]
  }
  return pool.slice(0, count)
}

// Python's round() sends exact halves to the even neighbour.
function percent(part: number, total: number) {
  const value = (part / total) * 100
  const floor = Math.floor(value)
  return value - floor === 0.5 ? floor + (floor % 2) : Math.round(value)
}

const optionsOf = (q: Question, order: number[]) => {
  const choices = [q.answer, ...q.wrong]
  return order.map((i) => choices[i])
}

const isOrder = (value: unknown): value is number[] =>
  Array.isArray(value) && value.length === 4 && [0, 1, 2, 3].every((i) => value.includes(i))

// The cookie comes from the browser, so anything malformed counts as "no quiz".
function readSession(req: Request): Session {
  const session: Session = { category: '', length: DEFAULT_LENGTH, quiz: [] }
  const raw = req.headers.get('cookie')?.match(new RegExp(`(?:^|;\\s*)${COOKIE}=([^;]*)`))?.[1]
  if (!raw) return session
  try {
    const stored = JSON.parse(Buffer.from(raw, 'base64url').toString('utf8'))
    if (categories.includes(stored.category)) session.category = stored.category
    if (LENGTHS.includes(stored.length)) session.length = stored.length
    if (
      Array.isArray(stored.quiz) &&
      stored.quiz.length <= Math.max(...LENGTHS) &&
      stored.quiz.every((s: StoredQuestion) => byId.has(s?.id) && isOrder(s.order))
    ) {
      session.quiz = stored.quiz
    }
  } catch {
    // Unreadable cookie: start over.
  }
  return session
}

const writeSession = (session: Session) =>
  `${COOKIE}=${Buffer.from(JSON.stringify(session)).toString('base64url')}; Path=/; HttpOnly; SameSite=Lax`

const page = (template: string, context: object) =>
  new Response(env.render(template, context), {
    headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'private, no-cache' },
  })

const redirect = (location: string, headers: Record<string, string> = {}) =>
  new Response(null, { status: 302, headers: { Location: location, ...headers } })

const methodNotAllowed = (allow: string) =>
  new Response('Method Not Allowed', { status: 405, headers: { Allow: allow } })

function showIndex(session: Session) {
  return page('index.html', {
    total: questions.length,
    categories: Object.fromEntries(categories.map((c) => [c, poolFor(c).length])),
    lengths: LENGTHS,
    selected_category: session.category,
    selected_length: session.length,
  })
}

async function startQuiz(req: Request, session: Session) {
  const form = await readForm(req)
  let category = form.get('category') ?? session.category
  if (!categories.includes(category)) category = ''
  let length = Number(form.get('length') ?? session.length)
  if (!LENGTHS.includes(length)) length = DEFAULT_LENGTH

  const pool = poolFor(category)
  const quiz = sample(pool, Math.min(length, pool.length)).map((q) => ({
    id: q.id,
    order: sample([0, 1, 2, 3], 4),
  }))
  return redirect('/quiz', { 'Set-Cookie': writeSession({ category, length, quiz }) })
}

function showQuiz({ quiz, category }: Session) {
  if (!quiz.length) return redirect('/')
  const items = quiz.map(({ id, order }, i) => {
    const q = byId.get(id)!
    return { ...q, options: optionsOf(q, order), number: i + 1 }
  })
  return page('quiz.html', { items, length: items.length, category })
}

async function showResult(req: Request, { quiz }: Session) {
  if (!quiz.length) return redirect('/')
  const form = await readForm(req)

  let score = 0
  let skipped = 0
  const byCategory = new Map<string, { right: number; total: number }>()
  const review = quiz.map(({ id, order }, i) => {
    const q = byId.get(id)!
    const options = optionsOf(q, order)
    const correctPos = order.indexOf(0)
    const raw = form.get(`q${i + 1}`) ?? ''
    const chosen = /^\d+$/.test(raw) && Number(raw) < options.length ? Number(raw) : null
    const correct = chosen === correctPos
    if (correct) score++
    if (chosen === null) skipped++
    const stats = byCategory.get(q.category) ?? { right: 0, total: 0 }
    byCategory.set(q.category, { right: stats.right + Number(correct), total: stats.total + 1 })
    return { ...q, number: i + 1, options, chosen, correct_pos: correctPos, correct }
  })

  const total = quiz.length
  const pct = percent(score, total)
  let message = 'განაგრძეთ ვარჯიში – მალე გაუმჯობესდებით! 📚'
  if (score === total) message = 'შესანიშნავია! ყველა პასუხი სწორია! 🎉'
  else if (pct >= 70) message = 'ძალიან კარგი შედეგია! 👏'
  else if (pct >= 40) message = 'კარგი მცდელობაა – გადახედეთ ქვემოთ მოცემულ განმარტებებს. 💪'

  const breakdown = categories
    .filter((c) => byCategory.has(c))
    .map((name) => {
      const stats = byCategory.get(name)!
      return { name, ...stats, pct: percent(stats.right, stats.total) }
    })
  return page('result.html', {
    review, score, total, pct, wrong: total - score - skipped, skipped, message, breakdown,
  })
}

// The "new quiz" buttons post an empty form, which may arrive without a content type.
async function readForm(req: Request) {
  return new URLSearchParams(await req.text())
}

export default async (req: Request) => {
  const { pathname } = new URL(req.url)
  const session = readSession(req)
  const isRead = req.method === 'GET' || req.method === 'HEAD'

  switch (pathname) {
    case '/':
      return isRead ? showIndex(session) : methodNotAllowed('GET, HEAD')
    case '/quiz':
      if (isRead) return showQuiz(session)
      return req.method === 'POST' ? startQuiz(req, session) : methodNotAllowed('GET, HEAD, POST')
    case '/result':
      return req.method === 'POST' ? showResult(req, session) : methodNotAllowed('POST')
    default:
      return new Response('Not Found', { status: 404 })
  }
}

export const config = { path: ['/', '/quiz', '/result'] }

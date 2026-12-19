import sys
A = "./assets/"

def pic(name, alt, attrs='width="100%"'):
    # GitHub's documented theme switch. Each image carries its own phone layout, so no width queries here.
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{A}{name}-dark.svg" />'
            f'<img src="{A}{name}-light.svg" {attrs} alt="{alt}" /></picture>')

def link(href, inner):
    return f'<a href="{href}">{inner}</a>'

btns = "&nbsp;&nbsp;".join(link(h, pic(f"btn-{k}", l, 'height="36"')) for k, l, h in [
    ("portfolio", "Portfolio", "https://ehaan.is-a.dev"),
    ("linkedin", "LinkedIn", "https://www.linkedin.com/in/ehaan-dadarkar-1694a8351/"),
    ("email", "Email", "mailto:dadarkarehaan@gmail.com")])
work = [("work-01", "MentorAI: AI learning platform for active recall and adaptive learning", "https://mentorai-prod.vercel.app/"),
        ("work-02", "Text2Dataset: AI document intelligence and dataset extraction", "https://github.com/Ehaan-Dadarkar/Text2Dataset"),
        ("work-03", "ResQNet: multi-agent disaster response system, live demo", "https://resqnet-ehaan-dadarkars-projects.vercel.app"),
        ("work-04", "VeriFace: browser-based facial attendance system", "https://veriface-prod.vercel.app/")]
# Each block is one line of HTML with no blank lines inside, so GitHub keeps every <picture> whole.
blocks = [
    "<div>" + pic("hero", "Ehaan Dadarkar — Full-Stack AI Engineer, Navi Mumbai, India") + "</div>",
    "I build AI agents, automation and web apps — from idea to shipped product. Currently levelling up computer vision and real-time ML.",
    "<p>" + btns + "</p>",
    "<div>" + pic("marquee", "AI agents, RAG systems, workflow automation, computer vision, full-stack apps") + "</div>",
    "<div>" + link("https://github.com/MODSetter/SurfSense", pic("plates", "GitHub activity, and 5 merged pull requests into SurfSense")) + "</div>",
    "<div>" + pic("head-work", "Selected work") + "".join(link(h, pic(n, a)) for n, a, h in work) + "</div>",
    "<div>" + pic("head-stack", "Tech stack") + pic("stack", "Stack: TypeScript, JavaScript, React, Next.js, Node.js, Express, Python, FastAPI, LangGraph, Supabase, PostgreSQL, MongoDB, Docker, Git, Vercel") + "</div>",
    "<div>" + link("mailto:dadarkarehaan@gmail.com", pic("footer", "Have a good idea? Let's make it real. Open to remote internships and freelance AI work.")) + "</div>",
]
open(sys.argv[1], "w").write("\n\n".join(blocks) + "\n")

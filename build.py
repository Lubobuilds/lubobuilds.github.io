"""Builds index.html and the zips from the skills folder. Run: python build.py"""
import glob,html,re,zipfile
E=html.escape
ORDER=[('Make the game',['browser-game-architecture','game-balance-bots','browser-game-qa','first-screen-fix','browser-game-release']),('Show it to people',['trailer-from-code','frame-by-frame-check','check-before-you-post','fair-model-duel'])]
SAY={'browser-game-architecture':'Start a browser game that opens with a double click and never loses a save.','game-balance-bots':'Let bots play hundreds of matches and tell you what is too easy.','browser-game-qa':'Seven checks a real player would thank you for.','first-screen-fix':'Find out why people open your project and leave.','browser-game-release':'Offline version, zip, page texts and which site to try first.','trailer-from-code':'Your game plays itself while a script films it.','frame-by-frame-check':'Catch the broken frame before your followers do.','check-before-you-post':'Every number gets a source or gets cut.','fair-model-duel':'Compare two AI models without cheating by accident.'}
PROMPTS=[('Find what is boring in my game','Play my game as a first-time player who has two minutes and no patience. Go turn by turn. After each turn write one line: what I decided, what changed, and whether I cared.\n\nThen list the three moments where I would have closed the tab. For each one, suggest the smallest change that fixes it. Do not add new features.'),
('Cut the steps before the fun','List every click, form and screen between opening my project and the first interesting thing that happens.\n\nFor each step say: keep, merge or delete, and why. Then build the version with the fewest steps. Every option I had before must still be reachable from one settings button.'),
('Review it like you will be blamed','Review the change you just made as if someone else wrote it and you will be blamed for the bugs.\n\nRun it. Try the empty case, the huge case, a phone screen and a reload in the middle. Show me what you ran and what came out. If you did not test something, say so in plain words.'),
('Explain it so I can decide','I am not an engineer. Explain the two best ways to do this in five sentences each: what I get, what it costs, what can go wrong.\n\nThen pick one and tell me why. No jargon. If you are guessing, say that you are guessing.')]
G='https://github.com/'
FREE=[('Build',[('webapp-testing','Anthropic','anthropics/skills/tree/main/skills/webapp-testing','Claude opens your web app in a real browser and tests it.'),('frontend-design','Anthropic','anthropics/skills/tree/main/skills/frontend-design','Pages that look designed, not generated.'),('skill-creator','Anthropic','anthropics/skills/tree/main/skills/skill-creator','Helps you write a skill of your own.'),('systematic-debugging','Jesse Vincent','obra/superpowers/tree/main/skills/systematic-debugging','Finds the cause of a bug before touching the code.'),('grill-me','Matt Pocock','mattpocock/skills/tree/main/skills/productivity/grill-me','Questions your plan until the weak spots show.'),('improve-animations','Emil Kowalski','emilkowalski/skills/tree/main/skills/improve-animations','Reviews motion in an interface and tightens it.')]),
('Video, art and games',[('hyperframes','HeyGen','heygen-com/hyperframes','Write HTML, get a rendered video.'),('video-use','Browser Use','browser-use/video-use','Edit footage by talking to a coding agent.'),('blender-skills','arjun988','arjun988/blender-skills','94 skills for models, materials and animation in Blender.'),('sprite-gen','aldegad','aldegad/sprite-gen','2D sprites and animation sheets for games.')])]
SITE='https://lubobuilds.github.io'
def group(L,folder,home,pre):
    o='<ul class="skills">'
    for k in L:
        md=open(f'{folder}/{k}.md',encoding='utf-8').read(); assert md.startswith(f'---\nname: {k}\n')
        cmd=f'curl -fsSL --create-dirs -o ~/{home}/{k}/SKILL.md {SITE}/{folder}/{k}.md'
        o+=f'<li><details><summary><span class="nm">{k}</span><span class="ds">{E(SAY[k])}</span></summary><div class="body"><div class="act"><button data-copy="s-{k}">Copy skill</button><button class="q" data-copy="c-{k}">Copy install command</button></div><code class="cmd" id="c-{k}">{E(cmd)}</code><pre id="s-{k}" tabindex="0">{E(md)}</pre></div></details></li>'
    return o+'</ul>'
rows=''.join(f'<h3>{t}</h3>'+group(L,'skills','.claude/skills','c') for t,L in ORDER); n=sum(len(L) for _,L in ORDER)
GPT=['image-brief','video-shot-prompt','second-opinion','plan-one-week']
SAY.update({'image-brief':'From a rough idea to a clear image request.','video-shot-prompt':'Three clean shots from one video prompt.','second-opinion':'An honest review of what another AI gave you.','plan-one-week':'A messy list becomes one week with a result.'})
gpt=group(GPT,'gpt-skills','.agents/skills','g')
pr=''.join(f'<article><h3>{E(t)}</h3><p id="p{i}">{E(x)}</p><button class="q" data-copy="p{i}">Copy prompt</button></article>' for i,(t,x) in enumerate(PROMPTS))
free=''.join(f'<h3>{t}</h3><ul class="free">'+''.join(f'<li><a class="nm" href="{G}{u}">{k}</a><span class="by">{E(a)}</span><span class="ds">{E(d)}</span></li>' for k,a,u,d in L)+'</ul>' for t,L in FREE)
def z(name,files,fix=lambda p:p):
    with zipfile.ZipFile(name,'w',zipfile.ZIP_DEFLATED) as f:
        for p in files: f.write(p,fix(p.replace('\\','/')))
z('lubo-skills.zip',sorted(glob.glob('skills/*.md'))+['LICENSE'],lambda p:re.sub(r'^[a-z-]*skills/(.+)\.md$',r'\1/SKILL.md',p)); z('chatgpt-skills.zip',sorted(glob.glob('gpt-skills/*.md'))+['LICENSE'],lambda p:re.sub(r'^gpt-skills/(.+)\.md$',r'\1/SKILL.md',p)); z('game-toolkit.zip',sorted(glob.glob('toolkit/*'))+['LICENSE'])
page=open('template.html',encoding='utf-8').read().replace('{{SKILLS}}',rows).replace('{{GPT}}',gpt).replace('{{PROMPTS}}',pr).replace('{{FREE}}',free).replace('{{N}}',{9:'Nine'}[n]); assert '{{' not in page
open('index.html','w',encoding='utf-8',newline='\n').write(page); print(n,'skills',len(page))

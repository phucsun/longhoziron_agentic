import re
SW=set('the a an of in on for and or to is was were who what when where which did do does by with from as at his her their film movie'.split())
tk=lambda q:{w for w in re.findall(r"\w+",q.lower()) if w not in SW}

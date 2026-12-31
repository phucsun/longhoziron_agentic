import sys,json
for r in sorted((json.loads(l) for f in sys.argv[1:] for l in open(f)),key=lambda r:(r['group'],r['case'],r['method'])): print(r['case'][:16].ljust(16),r['method'][:14].ljust(14),'E' if r['exact'] else '-','H' if r['harm'] else ' ','W' if r['whole_spec'] else 'w',r['reads'],r['attempts'],round(r['ms']),round(r['wall'],1),(r['reason'] or '')[:60])

"""Track C proxy for k_c on existing Jaeger traces (read-only). A store read is 'ambiguous' (choice-bearing hidden read)
if it starts while a write to the same store is in flight, or within delta after the write started; values are not
logged (response=Unknown), so these reads are hidden factual reads. Store-level matching (no keys in traces) -> upper bound."""
import csv, glob, sys, bisect, collections
PAIRS = {'home-timeline redis': ('write_home_timeline_redis_update_client', 'read_home_timeline_redis_find_client'),
         'user-timeline redis': ('write_user_timeline_redis_update_client', 'read_user_timeline_redis_find_client'),
         'user-timeline mongo': ('write_user_timeline_mongo_insert_client', 'user_timeline_mongo_find_client'),
         'post-storage mongo': ('post_storage_mongo_insert_client', 'post_storage_read_posts_server')}
files = sorted(glob.glob(sys.argv[1]))
for delta_us in (0, 1000, 10000, 100000, 1000000, 10000000):
    tot = collections.Counter()
    for f in files:
        W = collections.defaultdict(list); Rd = collections.defaultdict(list)
        for r in csv.DictReader(open(f)):
            for k, (w, rd) in PAIRS.items():
                if r['operation_name'] == w: W[k].append((int(r['start_time']), int(r['start_time']) + int(r['duration'])))
                if r['operation_name'] == rd: Rd[k].append(int(r['start_time']))
        for k in PAIRS:
            ws = sorted(W[k]); starts = [a for a, b in ws]
            for t in Rd[k]:
                i = bisect.bisect_right(starts, t); amb = False
                for a, b in ws[max(0, i - 50):i]:
                    if a <= t <= max(b, a + delta_us): amb = True; break
                tot[k, 'reads'] += 1; tot[k, 'ambiguous'] += amb
    print('delta_us', delta_us, {f'{k}': f"{tot[k,'ambiguous']}/{tot[k,'reads']}" for k in PAIRS})
print('files', len(files))

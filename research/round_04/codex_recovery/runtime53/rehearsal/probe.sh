#!/bin/bash
# Same probe for both arms, inside the node: HTTP compose-post, TCP to the Service VIP, and the DNAT port in the kernel.
W=$1; U=$2; for i in $(seq ${3:-2400}); do
t=$(date +%s.%N); d=$(iptables-save -t nat | grep -- 'socialnetwork/user-service' | grep -o 'to-destination [^ ]*' | sort -u | tr '\n' ' ' | sed 's/to-destination //g')
timeout 1 bash -c "</dev/tcp/$U/9090" 2>/dev/null && c=open || c=closed
h=$(curl -s -m 2 -o /dev/null -w '%{http_code} %{time_total}' -d 'username=username_1&user_id=1&text=probe53&media_ids=&media_types=&post_type=0' http://$W:8080/wrk2-api/post/compose)
echo "$t|${d% }|$c|$h"; sleep 0.15; done

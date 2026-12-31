# D2' (ban sua sau review REVISE)
Cau hoi: tai diem phan ky (cung prefix) giua run thanh cong va that bai, tac dong nhan qua cua quyet dinh do bang executed replay
  delta(s,a,b)=P(Y=1|do(a),s,pi)-P(Y=1|do(b),s,pi)
co du bao muc cai thien tren task CHUA GAP cua bai hoc sinh tu diem do khong: G(k)=E_{x~test}[P(Y=1|x,k)-P(Y=1|x,rong)] ?
Thiet ke: ALFWorld, model mo local. Cung mot generator/prompt/do dai bai hoc, chi doi diem phan ky dua vao:
 H = diem co delta-hat cao; R = diem phan ky ngau nhien ghep theo vi tri, loai task, do dai, so token; L = diem LLM tu quy trach nhiem; Null = bai hoc khong co trajectory.
Uoc luong delta tren bank replay A, bao cao tren bank B doc lap. Task nguon / chon / test tach nhau. Moi bai hoc co nhieu lan sinh.
Estimand chinh: G(H)-G(R), cluster theo cap bai hoc. Bien phu: G(H)-G(L), tuong quan delta-hat va G sau hieu chinh nhieu.
Gia thuyet H1: G(H)-G(R) > 0. Bac bo: can tren 90% CI < +0.05.
Dong gop neu dung: lan dau noi causal step attribution voi skill transfer. Neu sai: ket qua am noi rang attribution chinh xac khong phai nut co chai.
# Phan chung va tien le toi da tim thay (hay kiem tra lai)
- arXiv 2610.22984: experience "verified-correct" (kiem thu cong) tang source recovery nhung held-out <= no-experience o 4/5 cau hinh.
- arXiv 2610.10088 SkillSandbox 5.1: verify bang source task (replay 5 lan) gan nhu khong tach duoc skill huu ich/co hai tren ALFWorld; thu vien giu lai thap hon No Skill.
- arXiv 2608.19760: ALFWorld, 16 continuation/arm, tuong quan 2 bank Spearman 0.330; chi 3/172 contrast loai 0.
- arXiv 2606.08275 (Causal Agent Replay), 2606.05263 (counterfactual replay lam credit cho RL).
- Mo phong cua toi: 4/8/16 replay moi nhanh cho corr(delta-hat, delta) 0.42/0.55/0.68 khi sd(delta)=0.15; phat hien +6.4pp can khoang 24 cap bai hoc x 20-40 task x 2 run x 2 nhanh (1920-3840 episode), power 0.74-0.86.

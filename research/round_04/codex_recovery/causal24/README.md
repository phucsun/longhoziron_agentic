# #0024 · DEV kind
Từ thư mục này dùng Python 3. Chỉ giải nén nếu thiếu raw.

```sh
sha256sum -c lock.sha256
test -d raw || tar xzf traces.tar.gz
python3 -m unittest
python3 score.py | diff - results.txt
python3 replay.py
```

Archive SHA256 6dcc3322e2c5d8c03556c18ec9b80dcf88c4e62eab9afd2ca73251ebfa34535a.
Mỗi JSON lưu trạng thái trước, kế hoạch, số đọc, patch, trạng thái cuối, CPU ns và HTTP trace thành công. File train và twin có định dạng riêng trong run.py.
Replay hậu nghiệm in exact, harm, x còn sai, số khóa sửa và số tập rỗng. Không dùng replay để xác nhận.
Chỉ khi cần tái lập độc lập mới chạy dưới thư mục trống với tên cluster chưa tồn tại, Python có requests và PyYAML.

```sh
src="$PWD"
mkdir -p "$PWD/replication"
cd replication
kind create cluster --name stratus24cause --image kindest/node:v1.32.2 --kubeconfig "$PWD/admin.kube" --retain
python3 "$src/run.py" admin.kube
python3 "$src/score.py"
```

Không resume giữa case chưa hoàn tất nếu meter đã tồn tại. Tệp cấu hình quản trị chỉ giữ cục bộ.

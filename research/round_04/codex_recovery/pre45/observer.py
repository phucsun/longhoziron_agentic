"""Apply to private AIOpsLab copy only. Readers own a stable child and stop token."""
import sys
from pathlib import Path
p=Path(sys.argv[1])/'aiopslab/observer/trace_api.py'
s=p.read_text()
a=s.index('    def print_output')
b=s.index('    def is_port_in_use',a)
s=s[:a]+'''    def print_output(self, stream, process, stop):
        while not stop.is_set():
            ready, _, _ = select.select([stream], [], [], 0.1)
            if ready:
                line = stream.readline()
                if not line:
                    return
                print(line, end="")
            elif process.poll() is not None:
                return

'''+s[b:]
s=s.replace('            thread_out = threading.Thread(','''            self.stop_event = threading.Event()
            thread_out = threading.Thread(''',1)
for kind in ['stdout','stderr']:
 s=s.replace(f'args=(self.port_forward_process.{kind},)',f'args=(self.port_forward_process.{kind}, self.port_forward_process, self.stop_event)',1)
s=s.replace('            thread_out.start()', '            self.output_threads = [thread_out, thread_err]\n            thread_out.start()',1).replace('                print("Port forwarding failed.', '                self.stop_port_forward()\n                print("Port forwarding failed.',1)
a=s.index('    def stop_port_forward')
b=s.index('    def cleanup',a)
s=s[:a]+'''    def stop_port_forward(self):
        child = self.port_forward_process
        if child is None:
            return
        self.stop_event.set()
        if child.poll() is None:
            child.terminate()
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait(timeout=5)
        for reader in self.output_threads:
            reader.join(timeout=5)
            if reader.is_alive():
                raise TimeoutError("port-forward reader failed to stop")
        self.output_threads = []
        for stream in (child.stdout, child.stderr):
            if stream:
                stream.close()
        self.port_forward_process = None

'''+s[b:]
s=s.replace('                shell=True,','                shell=False,',1).replace('                command,\n                shell=False,','                command.split(),\n                shell=False,',1)
compile(s,str(p),'exec')
p.write_text(s)

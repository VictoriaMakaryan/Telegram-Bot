import sys
import time
from pathlib import Path
from agents.orchestrator import plan
from tools.slides import parse

if __name__ == '__main__':
    start = time.monotonic()
    chunks = parse(Path(sys.argv[1]).read_bytes())
    package = plan(chunks,50,'ML undergraduates','English','precision recall classification',print)
    Path('examples/sample_output.md').write_text(package['report']+'\n\n## Email\n\n'+package['body'])
    print(time.monotonic()-start)

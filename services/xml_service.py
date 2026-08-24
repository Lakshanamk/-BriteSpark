import argparse
import sys
import os

# Ensure benefits_register module can be imported
sys.path.insert(0, os.path.dirname(__file__))

from benefits_register.main import app, CHAOS_MODE

if __name__ == "__main__":
    import uvicorn

    parser = argparse.ArgumentParser(description="Legacy Benefits Register XML Microservice")
    parser.add_argument("--port", type=int, default=8082, help="Port to bind XML service")
    parser.add_argument("--failure-rate", type=float, default=0.40, help="Failure rate (0.0 to 1.0)")
    args = parser.parse_args()

    CHAOS_MODE["failure_rate"] = args.failure_rate
    print(f"============================================================")
    print(f" [Benefits Register XML Service] Running on Port {args.port}")
    print(f" Permanent Day 2 Failure Rate: {args.failure_rate * 100}%")
    print(f"============================================================")

    uvicorn.run(app, host="0.0.0.0", port=args.port, reload=False)

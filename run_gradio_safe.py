import sys
import logging

# Setup logging to file
logging.basicConfig(
    filename='gradio_startup.log',
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Test import
try:
    print("Starting import test...", flush=True, file=open('gradio_startup.log', 'a'))
    from pipeline.pincode_api import get_pincode_api_client
    print("✓ pincode_api imported", flush=True, file=open('gradio_startup.log', 'a'))
    
    from pipeline.agent import ElectionAgent
    print("✓ agent imported", flush=True, file=open('gradio_startup.log', 'a'))
    
    # Try to run app_gradio
    exec(open('app_gradio.py').read())
    
except Exception as e:
    import traceback
    with open('gradio_startup.log', 'a') as f:
        f.write(f"ERROR: {e}\n")
        f.write(traceback.format_exc())
    print(f"ERROR: {e}")
    sys.exit(1)

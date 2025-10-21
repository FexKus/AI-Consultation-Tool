import logging

# Configure the logger
logger = logging.getLogger("whatsapp_bot")
logger.setLevel(logging.INFO)

# Create console handler with formatting
handler = logging.StreamHandler()
handler.setLevel(logging.INFO)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)

# Add handler to logger
logger.addHandler(handler)

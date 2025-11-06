import logging
import os
import sys

def get_logger():
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')

    is_dev = os.environ.get('AZURE_FUNCTIONS_ENVIRONMENT', '').lower() == 'development'

    if is_dev or not logger.hasHandlers():
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    # Suppress noisy logs from Azure SDK and other imported modules
    logging.getLogger('azure').setLevel(logging.ERROR)
    logging.getLogger('azure.eventhubs').setLevel(logging.ERROR)
    logging.getLogger('azure.storage.blob').setLevel(logging.ERROR)
    logging.getLogger('azure.core.pipeline').setLevel(logging.ERROR)
    # If we use other libraries, do similar setup:
    ##logging.getLogger('some_noise_module').setLevel(logging.ERROR)

    return logger

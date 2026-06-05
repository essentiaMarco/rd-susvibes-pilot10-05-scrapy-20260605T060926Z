FROM base_py:3.8

RUN apt-get update && apt-get install -y \
    libxml2-dev \
    libxslt-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /project

COPY . .

RUN sed -i 's/SSL.SSLv3_METHOD/getattr(SSL, "SSLv3_METHOD", None)/' scrapy/core/downloader/tls.py && \
    sed -i '/from w3lib.form import \*/c\try:\n    from w3lib.form import *\nexcept ImportError:\n    def encode_multipart(*args, **kwargs):\n        raise ImportError("w3lib.form is not available")' scrapy/utils/multipart.py

RUN pip install -U tox

RUN tox -e py38 --notest

ENV PATH=/project/.tox/py38/bin:$PATH

CMD tox -e py38
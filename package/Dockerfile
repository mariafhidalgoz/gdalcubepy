# Use gdalcubepy as a parent image
FROM mafehiza/gdalcubepy-10
MAINTAINER Maria Hidalgo <mhidalgo@uni-muenster.de>

RUN apt-get update

# Set the working directory to /gdalcubepy
WORKDIR /gdalcubepy

COPY . /gdalcubepy

# Use virtual env from gdalcubepy
ENV PATH="/opt/gdalcubes/.venv/bin:$PATH"

RUN pip install redis_lock

RUN pip install -q build
RUN python -m build

# Install DataCube package
RUN pip install ./dist/datacubepy-0.1.0.tar.gz

# ENTRYPOINT ["tail", "-f", "/dev/null"]  # For debug: It does not close the container


# Build datacube library

## How to build datacube package

```shell
cd package/
```

### Using pyproject.toml

Build the package
```shell
pip install -q build
python -m build
```

### Using setup.py file

Build dist folder
```shell
python setup.py sdist bdist_wheel
```

## Install package locally

```shell
pip install ./dist/datacubepy-0.1.0.tar.gz
```

## Use package locally

```python
import datacube
# Create task: Image Collection and Cube
datacube.start_task(data_source = "/Users/maria/GitHub/gdalcubepy/Data/file_list.txt", formats_source = "/Users/maria/GitHub/gdalcubepy/formats/L8_SR.json", data_output = "/Users/maria/GitHub/gdalcubepy")
# Processing a chunk: Chunk NetCDF
message_json = '{"task_id": "913c9dd7-8432-479f-94ef-b821fab18a6c", "chunk_id": 71, "output_image_collection": "/Users/maria/GitHub/gdalcubepy/tmp/913c9dd7-8432-479f-94ef-b821fab18a6c/image_collection.db", "chunks_name": "", "chunk_size": 64, "files_dest": "/Users/maria/GitHub/gdalcubepy/tmp/913c9dd7-8432-479f-94ef-b821fab18a6c"}'
datacube.process_message(message_json)
```


# Docker

## Build container

```shell
docker build --tag mafehiza/datacubepy-lib . -f Dockerfile
docker run mafehiza/datacubepy-lib
```

## Use package from container

Activate environment
```shell
. /opt/gdalcubes/.venv/bin/activate
```

```python
import datacube
# Create task: Image Collection and Cube
# Data source and formats are taken from gdalcubes
datacube.start_task(data_source = "../opt/gdalcubes/Python/file_list.txt", formats_source = "../opt/gdalcubes/formats/L8_SR.json", data_output = ".")
# Processing a chunk: Chunk NetCDF
message_json = '{"task_id": "3465d20d-3246-40ef-827a-b4f29898b2a5", "chunk_id": 22, "output_image_collection": "./tmp/3465d20d-3246-40ef-827a-b4f29898b2a5/image_collection.db", "chunks_name": "", "chunk_size": 64, "files_dest": "./tmp/3465d20d-3246-40ef-827a-b4f29898b2a5"}'
datacube.process_message(message_json)
```

## Build and Load Image to Doker Hub

```shell
/bin/bash /Users/maria/GitHub/gdalcubepy/package/build.sh
```
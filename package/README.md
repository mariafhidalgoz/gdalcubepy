
# 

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

## Use package

```python
import datacube
# Create task: Image Collection and Cube
datacube.start_task(data_source = "/Users/maria/GitHub/gdalcubepy/Data/file_list.txt", formats_source = "/Users/maria/GitHub/gdalcubepy/formats/L8_SR.json", data_output = "/Users/maria/GitHub/gdalcubepy")
# Processing a chunk: Chunk NetCDF
message_json = '{"task_id": "913c9dd7-8432-479f-94ef-b821fab18a6c", "chunk_id": 71, "output_image_collection": "/Users/maria/GitHub/gdalcubepy/tmp/913c9dd7-8432-479f-94ef-b821fab18a6c/image_collection.db", "chunks_name": "", "chunk_size": 64, "files_dest": "/Users/maria/GitHub/gdalcubepy/tmp/913c9dd7-8432-479f-94ef-b821fab18a6c"}'
datacube.process_message(message_json)
```

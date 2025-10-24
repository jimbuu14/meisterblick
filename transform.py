import json
import os
from docling.document_converter import DocumentConverter    


if __name__ == "__main__":

    file_folder = "resources"
    texts_folder = "embeddings"

    converter = DocumentConverter()

    for filename in os.listdir(file_folder):
        if filename.endswith(".pdf"):
        
            doc = converter.convert(os.path.join(file_folder, filename)).document 
            #->auch für andere dokumententypen? ansonsten auf verschiedene anpassen

            markdown_output = doc.export_to_markdown()
            json_output = doc.export_to_dict()

            # print(markdown_output)
            # print(json_output)

            with open(os.path.join(texts_folder, filename.split(".")[0] + ".json"), "w") as f:
                json.dump(json_output, f, indent=2)

            with open(os.path.join(texts_folder, filename.split(".")[0] + ".md"), "w") as f:
                f.write(markdown_output)

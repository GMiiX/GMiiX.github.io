from flask import Flask, render_template, request, send_file
import pandas as pd
import io

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        file = request.files['file']
        if not file:
            return "No file uploaded"

        try:
            # Read the uploaded file
            # We use a simple check for file extension to decide how to read it.
            if file.filename.endswith('.csv'):
                df = pd.read_csv(file)
            elif file.filename.endswith(('.xls', '.xlsx')):
                df = pd.read_excel(file)
            else:
                return "Unsupported file type"

            # Assuming the file has 'Student Name' and 'Class' columns
            if 'Student Name' not in df.columns or 'Class' not in df.columns:
                return "CSV/Excel must have 'Student Name' and 'Class' columns"

            # Create an Excel writer
            output = io.BytesIO()
            writer = pd.ExcelWriter(output, engine='openpyxl')

            # Group by class and create a sheet for each class
            for class_name, data in df.groupby('Class'):
                data[['Student Name']].to_excel(writer, sheet_name=str(class_name), index=False)

            writer.close()
            output.seek(0)

            return send_file(
                output,
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                as_attachment=True,
                download_name='students.xlsx'
            )

        except Exception as e:
            return f"An error occurred: {e}"

    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)

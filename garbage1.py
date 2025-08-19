from flask import Flask,jsonify 
import random

app = Flask(__name__)

# API to get garbage level by can_id
@app.route('/garbage1', methods=['GET'])
def fun1():
    return jsonify( {"garbage" : random.randint(0, 3),
                    "long" : random.random()*(480236.8927145567-465018.6837980936)+465018.6837980936,
                    "lat" : random.random()*(4999133.661667693-4989516.631919687)+4989516.631919687} 
                  )

@app.route('/garbage2', methods=['GET'])
def fun2():
    return jsonify( {"garbage" : random.randint(0, 3),
                    "long" : random.random()*(480236.8927145567-465018.6837980936)+465018.6837980936,
                    "lat" : random.random()*(4999133.661667693-4989516.631919687)+4989516.631919687} 
                  )
@app.route('/garbage3', methods=['GET'])
def fun3():
    return jsonify( {"garbage" : random.randint(0, 3),
                    "long" : random.random()*(480236.8927145567-465018.6837980936)+465018.6837980936,
                    "lat" : random.random()*(4999133.661667693-4989516.631919687)+4989516.631919687} 
                  )
@app.route('/garbage4', methods=['GET'])
def fun4():
    return jsonify( {"garbage" : random.randint(0, 3),
                    "long" : random.random()*(480236.8927145567-465018.6837980936)+465018.6837980936,
                    "lat" : random.random()*(4999133.661667693-4989516.631919687)+4989516.631919687} 
                  )
@app.route('/garbage5', methods=['GET'])
def fun5():
    return jsonify( {"garbage" : random.randint(0, 3),
                    "long" : random.random()*(480236.8927145567-465018.6837980936)+465018.6837980936,
                    "lat" : random.random()*(4999133.661667693-4989516.631919687)+4989516.631919687} 
                  )
@app.route('/garbage6', methods=['GET'])
def fun6():
    return jsonify( {"garbage" : random.randint(0, 3),
                    "long" : random.random()*(480236.8927145567-465018.6837980936)+465018.6837980936,
                    "lat" : random.random()*(4999133.661667693-4989516.631919687)+4989516.631919687} 
                  )
@app.route('/garbage7', methods=['GET'])
def fun7():
    return jsonify( {"garbage" : random.randint(0, 3),
                    "long" : random.random()*(480236.8927145567-465018.6837980936)+465018.6837980936,
                    "lat" : random.random()*(4999133.661667693-4989516.631919687)+4989516.631919687} 
                  )
@app.route('/garbage8', methods=['GET'])
def fun8():
    return jsonify( {"garbage" : random.randint(0, 3),
                    "long" : random.random()*(480236.8927145567-465018.6837980936)+465018.6837980936,
                    "lat" : random.random()*(4999133.661667693-4989516.631919687)+4989516.631919687} 
                  )
@app.route('/garbage9', methods=['GET'])
def fun9():
    return jsonify( {"garbage" : random.randint(0, 3),
                    "long" : random.random()*(480236.8927145567-465018.6837980936)+465018.6837980936,
                    "lat" : random.random()*(4999133.661667693-4989516.631919687)+4989516.631919687} 
                  )
@app.route('/garbage10', methods=['GET'])
def fun10():
    return jsonify( {"garbage" : random.randint(0, 3),
                    "long" : random.random()*(480236.8927145567-465018.6837980936)+465018.6837980936,
                    "lat" : random.random()*(4999133.661667693-4989516.631919687)+4989516.631919687} 
                  )


if __name__ == '__main__':
    app.run(port=8000)

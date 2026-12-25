
def my_dec(func):
    def wrapper():
        print("***")
        func()
        print("***")
    return wrapper

@my_dec
def hello():
    print("Hello")

hello()


print("hello world")

new_str = "new string"
print(new_str)

name = input("Enter your name: ")
age = input("Enter your age: ")
occupation = input("Enter your occupation: ")
print(f"Hello, {name}! You are {age} years old and work as a {occupation}.")
games =['paul', 'mario', 'super mario']
print(f"Your favorite games are: {games[0]}, {games[1]}, and {games[2]}.")
games.extend(['mariam'])
print(games)

def say_hi(name):
    print(f"Hello, {name}!")
say_hi('lent')
secret_word = 'kent'
guess = ''
while guess != secret_word:
    guess = input("Guess the secret word: ")
    if guess == secret_word:
        print("You guessed it!")
    else:
        print("Try again.")
def exponent_function(base, exponent):

    result = 1
    for index in range(exponent):
        result *= base
    return result

print(exponent_function(2, 3))
nested_lists = [[1,2], [3,4], [5,6]]

vowels = ['a', 'e', 'i', 'o', 'u']

def translate_to_giraffe(word):
    for letter in word:
        if letter.lower() in vowels:
          word = word.replace(letter, 'g')
    return word

print(translate_to_giraffe('gOAt'))
employee_file = open('employee.txt', 'r');
employee_data = employee_file.read()
print(employee_data)

employee_file.close()

import random
random_numbers = random.sample(range(100),10)

print('random_numbers:',random_numbers)
best_score = random_numbers[0]

for num in random_numbers:
    if num > best_score:
        best_score = num

print('최대값', best_score)        


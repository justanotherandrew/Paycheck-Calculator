#Pay rates
base_rate = 41.68
differential_rate = 3.0

#Return calcs
def regular_pay(hours):
    return hours * base_rate

def overtime_pay(hours):
    return hours * (base_rate * 1.5)

def doubletime_pay(hours):
    return hours * (base_rate * 2)

def differential_pay(hours):
    return hours * differential_rate


#User inputs
regular = float(input("Regular Hours: "))
overtime = float(input("Overtime Hours: "))
doubletime = float(input("Double Time Hours: "))
differential = float(input("Differential Hours: "))

gross = regular_pay(regular) + overtime_pay(overtime) + doubletime_pay(doubletime) + differential_pay(differential)

print(f"Gross Pay: ${gross:.2f}")

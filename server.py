from AdvancedCalculator import AdvancedCalculator
from CalculatorSkeleton import CalculatorSkeleton

if __name__ == "__main__":
    service = AdvancedCalculator()
    skeleton = CalculatorSkeleton(50052, service)
    skeleton.start()
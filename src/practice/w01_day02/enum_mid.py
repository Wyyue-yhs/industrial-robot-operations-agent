from enum import Enum

class Priority(str,Enum):
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'


def parse_priority(raw:object)->Priority:
    # 意思是：如果
    # raw
    # # 不是字符串，就进入 if 并抛出错误。
    if not isinstance(raw,str):
        raise ValueError('Priority must be a string')
    try:
      return Priority(raw.strip().lower())
    except ValueError as exc:
      raise ValueError('"priority must be low, normal, or high') from exc

if __name__ == '__main__':

    print(parse_priority('low'))   # Priority.LOW
    print(parse_priority('medium')) # Priority.MEDIUM
    print(parse_priority('high').name)  #HIGH
    print(parse_priority('high').value) #high
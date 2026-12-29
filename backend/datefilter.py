from datetime import datetime, timedelta, UTC

# hash table of date cutoff ranges
def calculate_cutoff_range(date_range:str) -> datetime| None:
    if date_range == "any":
        return None
    
    ranges = {
        "day": 1,
        "week": 7,
        "month": 30,
        "year": 365
    }

    cutoff = ranges[date_range]

    
    cutoff_past = datetime.now(UTC) - timedelta(days=cutoff)
    return cutoff_past 

if __name__ == "__main__":
  print(f"Current time: {datetime.now(UTC)}")
  print(f"Any: {calculate_cutoff_range('any')}")
  print(f"Day: {calculate_cutoff_range('day')}")
  print(f"Week: {calculate_cutoff_range('week')}")
  print(f"Month: {calculate_cutoff_range('month')}")
  print(f"Year: {calculate_cutoff_range('year')}")
  print(f"Year: {calculate_cutoff_range('tomorrow')}")
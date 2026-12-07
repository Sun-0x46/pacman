import logging

def main():
    logging.basicConfig(
            level=logging.ERROR, 
            filename="course/app.log", 
            filemode="w", 
            format="%(asctime)s - %(levelname)s: %(message)s",
    )
    
    logging.error("fuck ya doin nigga!!")
    logging.critical("fuck ya doin nigga!!")
    str_value="string message"
    logging.critical("we can pass args just like printf '%s' | string", str_value)

if __name__ == "__main__":
    main()


"""
%s      --> string
%d/i    --> int
%r      --> reps: 'localhost', 'file_name'
%f      --> float
"""


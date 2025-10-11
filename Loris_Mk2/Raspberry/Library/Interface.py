import RPi.GPIO as GPIO
import time
#motor
pwmR = 32
pwmL = 33
La = 31
Lb = 29
Ra = 15
Rb = 13
sL = GPIO.PWM(pwmL,500)
sR = GPIO.PWM(pwmR,500)

def Init_Interface():#function to initialize every component of the GPIO
     try:
          #GPIO Mode (BOARD / BCM)
          GPIO.cleanup()
          GPIO.setmode(GPIO.BOARD)
          
          #set GPIO direction (IN / OUT)
          GPIO.setup(pwmR,GPIO.OUT)
          GPIO.setup(pwmL,GPIO.OUT)
          GPIO.setup(Ra,GPIO.OUT)
          GPIO.setup(Rb,GPIO.OUT)
          GPIO.setup(La,GPIO.OUT)
          GPIO.setup(Lb,GPIO.OUT)

          sL.start(1)
          sR.start(1)
          sL.ChangeDutyCycle(100) #da 0.0 a 100.0  
          sR.ChangeDutyCycle(100)
          print("SETUP INTERFACCE INPUT OUTPUT COMPLETED")

     except:
          print("ERROR WITH THE SETUP OF INTERFACE INPUTOUTPUT")


def Error_fixation(error):#function to fix the error with the range of dutycycle
     err_L = 0
     err_R = 0

     fixed = error*1000
     fixed = fixed/255
     fixed = fixed/10
     
     if fixed >50:
          err_L =  50 - fixed
     if fixed <50:
          err_R =   fixed
     
     return err_L , err_R

def Fwd(error):#Foward with an error
     GPIO.output(Lb, True)
     GPIO.output(La, False)
     GPIO.output(Rb, True)
     GPIO.output(Ra, False)
     errorL,errorR = Error_fixation(error)
     fixed_error = (error*1000)/255
     fixed_error = fixed_error/10
     sL.ChangeDutyCycle(100-errorL)
     sR.ChangeDutyCycle(100-errorR)


def Stop():#actually stop the robot
     GPIO.output(Lb, True)
     GPIO.output(La, True)
     GPIO.output(Rb, True)
     GPIO.output(Ra, True)
     print("Frenata brusca")
     GPIO.output(Lb, False)
     GPIO.output(La, False)
     GPIO.output(Rb, False)
     GPIO.output(Ra, False)


def Close():#to use for when the robot has completed his task
     Stop()
     GPIO.cleanup()
import RPi.GPIO as GPIO
import time
#motor

class Interface:
          def __init__(self):#function to initialize every component of the GPIO
               try:
                    self.pwmR = 32
                    self.pwmL = 33
                    self.La = 31
                    self.Lb = 29
                    self.Ra = 15
                    self.Rb = 13
                    
                    #GPIO Mode (BOARD / BCM)
                    GPIO.cleanup()
                    GPIO.setmode(GPIO.BOARD)
                    
                    #set GPIO direction (IN / OUT)
                    GPIO.setup(self.pwmR,GPIO.OUT)
                    GPIO.setup(self.pwmL,GPIO.OUT)
                    GPIO.setup(self.Ra,GPIO.OUT)
                    GPIO.setup(self.Rb,GPIO.OUT)
                    GPIO.setup(self.La,GPIO.OUT)
                    GPIO.setup(self.Lb,GPIO.OUT)
                    self.sL = GPIO.PWM(self.pwmL,500)
                    self.sR = GPIO.PWM(self.pwmR,500)
                    self.sL.start(1)
                    self.sR.start(1)
                    self.sL.ChangeDutyCycle(100) #da 0.0 a 100.0  
                    self.sR.ChangeDutyCycle(100)
                    self.print("SETUP INTERFACCE INPUT OUTPUT COMPLETED")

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

          def Fwd(self ,error):#Foward with an error
               GPIO.output(self.Lb, True)
               GPIO.output(self.La, False)
               GPIO.output(self.Rb, True)
               GPIO.output(self.Ra, False)
               errorL,errorR = self.Error_fixation(error)
               fixed_error = (error*1000)/255
               fixed_error = fixed_error/10
               self.sL.ChangeDutyCycle(100-errorL)
               self.sR.ChangeDutyCycle(100-errorR)


          def Stop(self):#actually stop the robot
               GPIO.output(self.Lb, True)
               GPIO.output(self.La, True)
               GPIO.output(self.Rb, True)
               GPIO.output(self.Ra, True)
               print("Frenata brusca")
               GPIO.output(self.Lb, False)
               GPIO.output(self.La, False)
               GPIO.output(self.Rb, False)
               GPIO.output(self.Ra, False)


          def Close(self):#to use for when the robot has completed his task
               self.Stop()
               GPIO.cleanup()
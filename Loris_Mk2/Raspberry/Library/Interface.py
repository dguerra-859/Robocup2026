import RPi.GPIO as GPIO
import time
import Library.utils as utils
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
                    print("pipotamo comincia l'interfaccia!")
                    #set GPIO direction (IN / OUT)
                    GPIO.setup(self.pwmR,GPIO.OUT)
                    GPIO.setup(self.pwmL,GPIO.OUT)
                    GPIO.setup(self.Ra,GPIO.OUT)
                    GPIO.setup(self.Rb,GPIO.OUT)
                    GPIO.setup(self.La,GPIO.OUT)
                    GPIO.setup(self.Lb,GPIO.OUT)
                    print("pipotamo comincia il pwm!")
                    self.sL = GPIO.PWM(self.pwmL,500)
                    self.sR = GPIO.PWM(self.pwmR,500)
                    print("pipotamo lavora per startare i pwm!")
                    self.sL.start(1)
                    self.sR.start(1)
                    print("pipotamo cambia il duty cycle dei pwm!")
                    self.sL.ChangeDutyCycle(100) #da 0.0 a 100.0                     
                    self.sR.ChangeDutyCycle(100)
                    print("SETUP INTERFACCE INPUT OUTPUT COMPLETED")

               except:
                    print("ERROR WITH THE SETUP OF INTERFACE INPUTOUTPUT")


          

          def Fwd(self ,error):#Foward with an error
               GPIO.output(self.Lb, True)
               GPIO.output(self.La, False)
               GPIO.output(self.Rb, True)
               GPIO.output(self.Ra, False)
               
               errorL , errorR = utils.Error_fixation(error)
               
               self.sL.ChangeDutyCycle(100-errorL)
               print("SL PWM :",100-errorL)
               self.sR.ChangeDutyCycle(100-errorR)
               print("SR PWM :",100-errorR )
               print("pipotamo riuscito")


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
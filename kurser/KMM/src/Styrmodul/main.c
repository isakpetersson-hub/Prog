// TODO: Hitta rimlig max torque på de olika servon
// Mer rörelser att göra, typ ta korg, manuell/auto pickup
// Lita mer på UART och bort arbeta 25 memcmp
// GUI för manuell styrning
// Ta reda på 90 graders värdet
// Försöka få en vara och korg

volatile int x;
volatile size_t test;

#define maxlength 14
#define motorlength 8

#define servo1max 0x3ff // Kollad
#define servo1min 0x000 // Kollad
#define servo2max 0x300 // Kollad
#define servo2min 0x100 // Kollad
#define servo4max 0x380 // Kollad
#define servo4min 0x100 // Kollad
#define servo6max 0x340 // Kollad
#define servo6min 0x100 // Kollad
#define servo7max 0x3ff // Kollad
#define servo7min 0x000 // Kollad
#define servo8max 0x375 // Kollad, skulle kunna sätta till 0x200 och bara använda den sidan
#define servo8min 0x000 // Kollad

// Pick up ready
// Gissning 2 0x200
// Gissning 4 0x180
// Gissning 6 0x200

// Antar att man kan göra hela på en array

// Resting
// Gissning 6 0x300
// Gissning 2 0x101
// Gissning 4 0x101

uint8_t RestingData[maxlength] = {5, 0x02, 0x00, 0x01, 0x01, 0x01, 0x01, 0x03, 0x00, 0x02, 0x00, 0x02, 0x00, 103}; // Add checksum
	
uint8_t PickUpData[maxlength]  = {5, 0x03, 0x35, 0x02, 0x00, 0x01, 0x80, 0x02, 0x00, 0x02, 0x00, 0x02, 0x00, 10};  // 0x335 vänster
	
uint8_t PickUpDataR[maxlength]  = {5, 0x00, 0xCB, 0x02, 0x00, 0x01, 0x80, 0x02, 0x00, 0x02, 0x00, 0x02, 0x00, 88}; // 0x0CB höger
	
uint8_t GrabData[maxlength]  = {5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x00, 0x00, 19};
	
uint8_t UnGrabData[maxlength]  = {5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x02, 0x00, 202};
=======
uint8_t RestingData[maxlength] = {5, 0x02, 0x00, 0x01, 0x01, 0x01, 0x01, 0x03, 0x00, 0x02, 0x00, 0x02, 0x00, 103}; // Add checksum
	
uint8_t PickUpData[maxlength]  = {5, 0x03, 0x35, 0x02, 0x60, 0x01, 0x80, 0x03, 0x00, 0x02, 0x00, 0x02, 0x00, 10};  // 0x335 vänster

uint8_t PickUpDataR[maxlength]  = {5, 0x00, 0xCB, 0x02, 0x00, 0x01, 0x80, 0x02, 0x00, 0x02, 0x00, 0x02, 0x00, 88}; // 0x0CB höger
//									   1	 	   2           4           6           7           8           
uint8_t PickUpDataR2[maxlength]  = {5, 0x00, 0xCB, 0x02, 0x70, 0x01, 0xD0, 0x01, 0x80, 0x02, 0x00, 0x02, 0x00, 88}; // 0x0CB höger
	
uint8_t GrabData[maxlength]  = {5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x00, 0x80, 19};
	
uint8_t UnGrabData[maxlength]  = {5, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x04, 0x00, 0x02, 0x00, 202};
	
uint8_t DropoffData[maxlength] = {5, 0x02, 0x30, 0x01, 0x01, 0x01, 0x01, 0x01, 0xD0, 0x02, 0x00, 0x04, 0x00, 103}; // Add checksum
	
uint8_t CartData[maxlength] = {5, 0x02, 0x00, 0x01, 0xA0, 0x04, 0x00, 0x04, 0x0, 0x04, 0x00, 0x04, 0x00, 103};

volatile unsigned int BAUD0 = 207; // baud rate 9.6k when U2X0 = 1
							   // error 0.2%
volatile unsigned int BAUD1 = 0;   // baud rate 1M, U2X1 = 0

volatile uint8_t UART0_data[maxlength];
volatile uint8_t index = 0;
volatile uint8_t packet_length = 0;
volatile uint8_t packet_ready = 0;

int ServoTestData[maxlength] = {5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 209};

int Reboot[7] = {6, 0xFF, 0xFF, 0x00, 0x02, 0x06, 0xF7};
int Ping[7] = {6, 0xFF, 0xFF, 0x01, 0x02, 0x01, 0xFB};	
int LedOn[9] = {8, 0xFF, 0xFF, 0xFE, 0x04, 0x03, 0x19, 0x01, 0xE0};
int LedOff[9] = {8, 0xFF, 0xFF, 0xFE, 0x04, 0x03, 0x19, 0x00, 0xE1};

int TorqueEnable[9] = {8, 0xFF, 0xFF, 0xFE, 0x04, 0x03, 0x18, 0x01, 0xE1};
int TorqueDisable[9] = {8, 0xFF, 0xFF, 0xFE, 0x04, 0x03, 0x18, 0x00, 0xE2}; // 11D Hex
//int GoalPosition1[10] = {9, 0xFF, 0xFF, 0xFE, 0x05, 0x03, 0x1E, 0x00, 0x02, 0xD9}; // Mitten
//int GoalPosition2[10] = {9, 0xFF, 0xFF, 0xFE, 0x05, 0x03, 0x1E, 0xFE, 0x03, 0xDA}; // Nere vänster
//int GoalPosition3[10] = {9, 0xFF, 0xFF, 0xFE, 0x05, 0x03, 0x1E, 0x00, 0x00, 0xDB}; // Nere höger
//int GoalPositionettnoll[10] = {9, 0xFF, 0xFF, 0xFE, 0x05, 0x03, 0x1E, 0x01, 0x00, 0xDA};
//int GoalPositionFF3[10] = {9, 0xFF, 0xFF, 0xFE, 0x05, 0x03, 0x1E, 0xFE, 0x03, 0xDA};
//int GoalPositionderas[10] = {9, 0xFF, 0xFF, 0x01, 0x05, 0x03, 0x1E, 0xF4, 0x01, 0xE3};
//int GoalPositionDebug[10] = {9, 0xFF, 0xFF, 0x01, 0x05, 0x04, 0x1E, 0x00, 0x02, 0xD5};
int MoveSpeed1[10] = {9, 0xFF, 0xFF, 0xFE, 0x05, 0x03, 0x20, 0x3f, 0x00, 0xD7};
int MoveSpeed2[10] = {9, 0xFF, 0xFF, 0xFE, 0x05, 0x03, 0x20, 0x05, 0xDC, 0xF8}; // 207
int CWAngle[10] = {9, 0xFF, 0xFF, 0xFE, 0x05, 0x03, 0x06, 0x00, 0x00, 0xF3}; // 10D
int CWAngle0[10] = {9, 0xFF, 0xFF, 0xFE, 0x05, 0x03, 0x06, 0x00, 0x00, 0xF3}; // 10C
int CCWAngle[10] = {9, 0xFF, 0xFF, 0xFE, 0x05, 0x03, 0x08, 0xFF, 0x03, 0xEF}; // 10E
int CCWAngle0[10] = {9, 0xFF, 0xFF, 0xFE, 0x05, 0x03, 0x08, 0x00, 0x00, 0xF1}; 
int EnableStatus[9] = {8, 0xFF, 0xFF, 0x01, 0x04, 0x03, 0x10, 0x02,0xE5};
int SetBaudRate[9] = {8, 0xFF, 0xFF, 0x01, 0x04, 0x03, 0x04, 0x01,0xF2};
int SetMaxTorque8[10] = {9, 0xFF, 0xFF, 0x08, 0x05, 0x03, 0x0E, 0x20, 0x00, 0x00};

// arm setup
//write
int IDOne[9] = {8, 0xff, 0xff, 0xfe, 0x04, 0x03, 0x03, 0x01, 0xf6};
int IDTwo[9] = {8, 0xff, 0xff, 0xfe, 0x04, 0x03, 0x03, 0x02, 0xf5};
int IDThree[9] = {8, 0xff, 0xff, 0xfe, 0x04, 0x03, 0x03, 0x03, 0xf4};
int IDFour[9] = {8, 0xff, 0xff, 0xfe, 0x04, 0x03, 0x03, 0x04, 0xf3};
int IDFive[9] = {8, 0xff, 0xff, 0xfe, 0x04, 0x03, 0x03, 0x05, 0xf2};
int IDSix[9] = {8, 0xff, 0xff, 0xfe, 0x04, 0x03, 0x03, 0x06, 0xf1};
int IDSeven[9] = {8, 0xff, 0xff, 0xfe, 0x04, 0x03, 0x03, 0x07, 0xf0};
int IDEight[9] = {8, 0xff, 0xff, 0xfe, 0x04, 0x03, 0x03, 0x08, 0xef};
	
int LedOnOne[9] = {8, 0xFF, 0xFF, 0x01, 0x04, 0x03, 0x19, 0x01, 0xDD};
int LedOffOne[9] = {8, 0xFF, 0xFF, 0x01, 0x04, 0x03, 0x19, 0x00, 0xDE};
	
int LedOnTwo[9] = {8, 0xFF, 0xFF, 0x02, 0x04, 0x03, 0x19, 0x01, 0xDC};
int LedOffTwo[9] = {8, 0xFF, 0xFF, 0x02, 0x04, 0x03, 0x19, 0x00, 0xDD};
	
int LedOnThree[9] = {8, 0xFF, 0xFF, 0x03, 0x04, 0x03, 0x19, 0x01, 0xDB};
int LedOffThree[9] = {8, 0xFF, 0xFF, 0x03, 0x04, 0x03, 0x19, 0x00, 0xDC};
	
int LedOnFour[9] = {8, 0xFF, 0xFF, 0x04, 0x04, 0x03, 0x19, 0x01, 0xDA};
int LedOffFour[9] = {8, 0xFF, 0xFF, 0x04, 0x04, 0x03, 0x19, 0x00, 0xDB};
	
int LedOnFive[9] = {8, 0xFF, 0xFF, 0x05, 0x04, 0x03, 0x19, 0x01, 0xD9}; 
int LedOffFive[9] = {8, 0xFF, 0xFF, 0x05, 0x04, 0x03, 0x19, 0x00, 0xDA};
	
int LedOnSix[9] = {8, 0xFF, 0xFF, 0x06, 0x04, 0x03, 0x19, 0x01, 0xD8}; 
int LedOffSix[9] = {8, 0xFF, 0xFF, 0x06, 0x04, 0x03, 0x19, 0x00, 0xD9};

int LedOnSeven[9] = {8, 0xFF, 0xFF, 0x07, 0x04, 0x03, 0x19, 0x01, 0xD7};
int LedOffSeven[9] = {8, 0xFF, 0xFF, 0x07, 0x04, 0x03, 0x19, 0x00, 0xD8};
	
int LedOnEight[9] = {8, 0xFF, 0xFF, 0x07, 0x04, 0x03, 0x19, 0x01, 0xD6};
int LedOffEight[9] = {8, 0xFF, 0xFF, 0x07, 0x04, 0x03, 0x19, 0x00, 0xD7};
		
int IDTest[9] = {8, 0xff, 0xff, 0xfe, 0x04, 0x03, 0x03, 0x01, 0x00};
	
int Action[7] = {6, 0xff, 0xff, 0xfe, 0x02, 0x05, 0xFA};
	
void UART0_init(void);
void interrupt_init(void);
void UART1_init(void);
void UART0_Transmit(unsigned char data);

void process_motor(uint8_t data[]);
void servo_instruction(void);
int checksumCalc(int vect[]);
void PWM_init();




// Counter = 0

// Förslag på avbrott-kod

uint8_t gencrc(const uint8_t *data, size_t len)
{
	
	uint8_t crc = 0xFF;
	for (size_t i = 0; i < len; i++) {
		crc ^= data[i];
		for (size_t j = 0; j < 8; j++) {
			if ((crc & 0x80) != 0)
			crc = (uint8_t)((crc << 1) ^ 0x31);
			else
			crc <<= 1;
		}
	}
	return crc;
}

ISR(USART0_RX_vect)
	{
		uint8_t byte = UDR0;

		if(index == 0)
		{
			if(byte == 5)
			{
				packet_length = maxlength;
			}
			else if(byte == 6)
			{
				packet_length = motorlength;
			}
			else
			{
				index = 0;
				return;
			}
		}

		UART0_data[index++] = byte;

		if(index >= packet_length)
		{
			volatile uint8_t crc = gencrc(UART0_data, packet_length - 1);
			if (crc == UART0_data[packet_length - 1])
			{
				packet_ready = 1;
				for(int i = 0; i < packet_length; i++)
				{
					UART0_Transmit(UART0_data[i]);
				}
			}
			else
			{ //om fel skicka den berknade checksumma hos avr
				// TODO: Varför åker vi in i elsen när vi har rätt crc?
				UART0_Transmit(crc);
			}

			index = 0;
		}
	}
	
// Initiating TXD1 and RXD1
// ATmega <-> robot arm
void UART1_init(void){
	// Set baud rate
	UBRR1H = (unsigned char)(BAUD1);
	UBRR1L = (unsigned char)(BAUD1);

	//Enable receiver and transmitter
	UCSR1B = (1<<RXEN1)|(1<<TXEN1);
	//Set format: 8 data, 1 stop bit
	//For two stop bits sett USBS1 to one
	UCSR1C = (3<<UCSZ10);
	
}


int main(void)
{
	// Set up ports
	DDRA = 0xff;
	DDRB = 0xff; //PORTB when printing
	DDRD = 0x02;
	//PORTD = 0;
	PORTA = 0;

	//ADMUX = ( 1<<ADLAR); //AVCC reference, placed on left
	//ADCSRA = (1<<ADEN | 1<<ADIE | 1<<ADPS2); // Enable ADC, Enable ADC interrupt, prescaler 16
	// Set up timer0 in CTC mode, interrupt every 125 clk/8 cycle
	//EIMSK = (1<<TIMER0_COMPA_vect); // Interrupt at INTo
	MCUCR = (1<<ISC01 | 1<<ISC00); // Rising edge trigger
	
	
	PWM_init();
	UART0_init();
	UART1_init();
	
	interrupt_init();
	sei();

	servo_instruction();
	
	volatile uint8_t crc = gencrc(PickUpDataR, 9);
	process_servo(RestingData);
	// Initiating A/D-converter
		
	while (1) {
		uint8_t ready;
		uint8_t working_data[maxlength];
		
		ready = packet_ready;
		
		
		
		if(ready){
			
			cli();
			memcpy(working_data, UART0_data, maxlength);
			sei();
			
			if (working_data[0] == 5) { // Servo

				volatile uint8_t equalsRest = memcmp(working_data, RestingData, maxlength);
				volatile uint8_t equalsPickUp = memcmp(working_data, PickUpData, maxlength);
				volatile uint8_t equalsPickUpR = memcmp(working_data, PickUpDataR, maxlength);
				volatile uint8_t equalsGrab = memcmp(working_data, GrabData, maxlength);
				volatile uint8_t equalsUnGrab = memcmp(working_data, UnGrabData, maxlength);
				
				//if (equalsRest == 0 || equalsPickUp == 0 || equalsPickUpR == 0 || equalsGrab == 0 || equalsUnGrab == 0) {
					process_servo(working_data);
				//}

			} else if (working_data[0] == 6) { // Motor
				process_motor(working_data);
				
			}
			
			packet_ready = 0;
		}
		
	} 

	// current_target = temp_target

	
	// if current_target[0] = 1
		// do servo stuff
		//set angletarget(s)
		//enable torque
	
	// else:
		// do wheel stuff	
}

	
	

void PWM_init(){
	DDRD = 0xFF;
	
	// Configure Control Register
	TCCR1A = (1<< COM1A1) | (1<<COM1B1) | (1<<WGM11);
	TCCR1B = (1<<WGM13)    | (1<<WGM12)   | (1<<CS11);
	
	// ICR1 is top value for counter decides PWM-frequencies = 1kHz
	// ICR1 lowest is 999 for prescaler = 8
	ICR1   = 1999;
}

void interrupt_init(void){
	UCSR0B |= (1<<RXCIE0);
	
}
// Initiating TXD0 and RXD0
// Raspberry <-> ATmega
void UART0_init(void){
	// Set baud rate
	UBRR0H = (unsigned char)(BAUD0>>8);
	UBRR0L = (unsigned char)(BAUD0);
	
	//Double speed
	UCSR0A = (1<<U2X0);
	//Enable receiver and transmitter
	UCSR0B = (1<<RXEN0)|(1<<TXEN0);
	//Set format: 8 data, 1 stop bit
	//For two stop bits sett USBS0 to one
	UCSR0C = (3<<UCSZ00);
	
}

/*
Byte 0: Packet typ
Byte 1: Direction left
Byte 2: Left high byte
Byte 3: Left low byte
Byte 4: Direction Right
Byte 5: Right high byte
Byte 6: Right low byte
*/		
void process_motor(uint8_t data[]){
	// behöver avgöra direction genom PORTA
	// framåt är PA0=1, PA1=0
	// vrid 180 grader för att vända motorn PA0=PA1= 0 eller 1
	
	
	uint8_t dir_left = data[1];
	uint8_t dir_right = data[4];
	uint16_t left_speed = ((uint16_t)data[2] << 8) | data[3];
	uint16_t right_speed = ((uint16_t)data[5] << 8) | data[6];
	
	if(dir_left == 1){
		PORTA &= ~(1<<PA0);
	}else{
		PORTA |= (1<<PA0);
	}
	
	if(dir_right == 1){
		PORTA |= (1<<PA1);
	}else{
		PORTA &= ~(1<<PA1);	
	}	
	
	//OCR1B = left_speed; // PD4 left
	OCR1B = left_speed;
	OCR1A = right_speed; // PD5 right
}

void forWait(int iterations){
	for (int i = 0; i < iterations; i++) {
		x = x++;
	}
}

void servo_instruction(){
		send_message(TorqueDisable);
		forWait(100);
		
		send_message(LedOffEight);
		forWait(100);

		volatile int check = checksumCalc(MoveSpeed1);
		MoveSpeed1[9] = check;
		send_message(MoveSpeed1);
		forWait(100);
		
		check = checksumCalc(SetMaxTorque8);
		SetMaxTorque8[9] = check;
		send_message(SetMaxTorque8);
		forWait(100);
		
		send_message(CCWAngle);
		forWait(100);
				
		send_message(CWAngle);
		forWait(100);
				

		//moveDirection(0x101, 4);
		//send_message(Action);
		send_message(TorqueEnable);
		forWait(1000);
		
		//send_message(TorqueDisable);
}

/* Transmission of Data */
void UART0_Transmit( unsigned char data ) {
	/* Wait for empty transmit buffer */
	while ( !( UCSR0A & (1<<UDRE0)));
	/* Put data into buffer, sends the data */
	UDR0 = data;
}

/* Receiving Data Max 8 bits*/
//unsigned char UART0_Receive( void ) {
int UART0_Receive( void ) {
	/* Wait for data to be received */
	while ( !(UCSR0A & (1<<RXC0)) );
	/* Get and return received data from buffer */
	return UDR0;
}

void process_servo(uint8_t vect[]) {

	
	/*
	volatile int y[maxlength];
	
	volatile int z = vect[1] << 8;
	volatile int a = vect[2];
	
	memcpy(y, vect, maxlength);
	
	volatile int x = (vect[1] << 8) + vect[2];
	*/
	
	// Shift HiByte 8 bites left and add LoByte for each group
	// Servo 1
	//volatile uint16_t x = (vect[1] << 8) + vect[2];
	moveDirection((vect[1] << 8) + vect[2], 1);
	
	// Servo 2 & 3
	moveDirection((vect[3] << 8) + vect[4], 2);
	
	// Servo 4 & 5
	moveDirection((vect[5] << 8) + vect[6], 4);
	
	// Servo 6
	moveDirection((vect[7] << 8) + vect[8], 6);
	
	// Servo 7
	moveDirection((vect[9] << 8) + vect[10], 7);
	
	// Servo 8
	moveDirection((vect[11] << 8) + vect[12], 8);
	
	// Execute all after regwrites have been done
	send_message(Action);
	
}


int send_message(int vect[]){
		
		//DDRD = 0x02;
		UCSR1B = (1<<TXEN1) | (0<<RXEN1);
		PORTA = 0;
		
		for (int i = 0; i < 12; i++) {
			x = x++;
		}
		
		for (int j = 1; j < vect[0]+1; j++) {
			while ( !( UCSR1A & (1<<UDRE1)));
			UDR1 = vect[j];
		}
		while ( !( UCSR1A & (1<<UDRE1)));
		
		 //PORTA |= (1<<PA3);
		/*PORTA = 4;	
		DDRD = 0x00;
		UCSR0B = (0<<TXEN0) | (1<<RXEN0);
		*/
		/*
		volatile int id = 0;
		volatile int length = 0;
		
		volatile int FF = 0;
		
		for (int i = 0; i < 4; i++) {
			while ( !(UCSR0A) & (1<<RXC0));
			if (i == 2) {
				id = UDR0;
			} else if (i == 3) {
				length = UDR0;
			} else {
				FF = UDR0;
			}
		}
		
		volatile int data[9] = {};
		for (int i = 0; i < length; i++) {
			while ( !(UCSR0A) & (1<<RXC0));
			data[i] = UDR0;
		}

		*/
}


void setIDOne(){
	send_message(IDOne);
	send_message(LedOnOne);
}

void setIDTwo(){
	send_message(IDTwo);
	send_message(LedOnTwo);
}

bool isAngleAllowed(int targetPos, int group){
	switch (group){
		case 1:
			return (targetPos >= servo1min && targetPos <= servo1max);
			break;
		case 2:
			return (targetPos >= servo2min && targetPos <= servo2max);
			break;
		case 4:
			return (targetPos >= servo4min && targetPos <= servo4max);
			break;
		case 6:
			return (targetPos >= servo6min && targetPos <= servo6max);
			break;
		case 7:
			return (targetPos >= servo7min && targetPos <= servo7max);
			break;
		case 8:
			return (targetPos >= servo8min && targetPos <= servo8max);
			break;
	}
}


// Takes targetPos for angle on motor, if group is part of pair, also send angle to other servo
// Pairs are group 2 and 4 and rest are singular
// If group is invalid, message is ignored
// DO NOT change unless with knowledge and intention, modification to synchronous movement may cause hardware failure
int moveDirection(int targetPos, int group){
	if (isAngleAllowed(targetPos, group)) {
		if (group == 1 || group == 2 || group == 4 || group == 6 || group == 7 || group == 8){
			volatile int HiByte = targetPos >> 8;
			volatile int LoByte = targetPos & 0x00FF;

			volatile int GoalTemp[10] = {9, 0xFF, 0xFF, group, 0x05, 0x04, 0x1E, LoByte, HiByte, 0x00};
			
			volatile int Goal1Sum = checksumCalc(GoalTemp);
			GoalTemp[9] = Goal1Sum;
			
			send_message(GoalTemp);
		}
		
		if (group == 2 || group == 4) {
			volatile int targPosInv = 0x3ff-targetPos;
			
			volatile int HiByteInv = targPosInv >> 8;
			volatile int LoByteInv = targPosInv & 0x00FF;
			
			volatile int GoalTempInv[10] = {9, 0xFF, 0xFF, group+1, 0x05, 0x04, 0x1E, LoByteInv, HiByteInv, 0x00};
			
			volatile int Goal1SumInv = checksumCalc(GoalTempInv);
			GoalTempInv[9] = Goal1SumInv;
			
			send_message(GoalTempInv);
		}

		//send_message(Action);
	}
	
}

int checksumCalc (int vect[]){
	volatile int tempSum = 0;
	for (int i = 3; i < vect[0]; i++){
		tempSum += vect[i];
	};
	
	return (~tempSum & 0xFFFF);
}


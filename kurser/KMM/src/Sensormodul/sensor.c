#include <avr/io.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdbool.h>
//#include <avr/interrupt.h>

#define F_CPU 16000000UL // 16MHz, för delayen ska ha referens
//  ______F_CPU/________ -1			 USART0 Baud Rate Register(UBRR0)
#define UBRR0_VAL ((uint16_t)207)	// ((16/2)(BAUD=9600)))				beräknas med BAUD-rate 9600, och double speed för minskat avrundningsfel(kanske inte nödvändigt vid denna baudrate egentligen)
#include <avr/delay.h>


#define SKENA1 0x45			// läs från skena 1 // högerjusterat, extern referensevolt från AVCC, ADC5 som ingång
#define SKENA2 0x46			// läs från skena 2 // högerjusterat, extern referensevolt från AVCC, ADC6 som ingång
#define DEFAULT 0x45
#define BLACK_TRESHOLD 300 //för att avgöra om det är svart tejp


#define SLA_ADDR_W 0x42		// ADRESS TILL GYROSENSORN
#define SLA_ADDR_R 0x43
#define Z_CORD_MSB 0x05		//autoincrement till LSB(0x06)
//statuskoder för gyrosensorn
#define READ_MODE_STATUS_CODE 0x40
#define WRITE_MODE_STATUS_CODE 0x18
#define RM_RESIVED_DATA_ACK 0x50
#define WM_RESIVED_DATA_ACK 0x28
#define START_STATUS_CODE 0x08
#define REPEATED_START_STATUS_CODE 0x10
typedef enum {LINJE, ULTALJUD, GYRO} SENDER;


volatile unsigned int BAUD0 = 207; // baud rate 9.6k when U2X0 = 1

//SENDER sender;
/**  Linjesensorns variabler **/
uint32_t viktat_utslag_linje =  0;
uint16_t tot_utslag_linje = 0;
uint32_t sensor_pattern = 0;

/**  Ultraljudsensorns variabel **/
uint32_t echo_svar_ultraljud = 0;

/**  Gyroesensorns variabler **/
uint8_t z_msb = 0;
uint8_t z_lsb = 0;

/**** deklarering av (hjälp)funktioner ****/

void sensormodul_init();
void Send_values(SENDER sender);
void linjesensor();
void ultraljudsensor();

void START(uint8_t stat_code);
void STOP();
void TRANSMIT_ADDRESS_OR_DATA(uint8_t addr, uint8_t R_W_status_code);
void READ_DATA_WITH_ACK(uint8_t *res);
void READ_DATA_WITH_NACK(uint8_t *res);
void gyroesensor();

//uart grejer
void UART0_Transmit( unsigned char data );
int UART0_Receive( void );
uint8_t gencrc(const uint8_t *data, size_t len);


int main(void)
{
	sensormodul_init();
	while (1)
	{
		uint8_t sensor_type = UART0_Receive();
		if ( sensor_type == 1){
			linjesensor();
			Send_values(LINJE);
			} else if ( sensor_type == 2 ){
			ultraljudsensor();
		}
		//gyroesensor();	//Ta bort?
	}
}

//ISR(ADC_vect){  // uppdatera med datat som ska skickas till rasberryn(?)(kanske fel plats...)
//viktat_utslag_linje += (sensor*ADCH);
//tot_utslag_linje += ADCH;
//}

//void pick_sensor(uint8_t addr)
//{
//uint8_t mask = 1 << 0; // skapa en bitmask för första pos i addr
//PORTA |= (((addr & mask) >> 0) << PA0); // skicka ut värdet från första pos till pin a0
//
//}

void Send_values(SENDER sender)
{
	uint8_t success  = 0;
	uint8_t crc_val = 0;
	switch (sender) {
		case LINJE:
		{
			/*  packa allt i en array */
			uint8_t datapaket[17];
			datapaket[0] = 1;
			datapaket[1] = (unsigned char)(viktat_utslag_linje>>24);	// 4 bytes av viktade datan, MSB Först
			datapaket[2] = (unsigned char)(viktat_utslag_linje>>16);
			datapaket[3] = (unsigned char)(viktat_utslag_linje>>8);
			datapaket[4] = (unsigned char)viktat_utslag_linje;
			
			datapaket[5] = (unsigned char)(tot_utslag_linje>>8);		// 2 bytes av totala datan, MSB Först
			datapaket[6] = (unsigned char)tot_utslag_linje;
			
			datapaket[7] = (unsigned char)(sensor_pattern >> 8);
			datapaket[8] = (unsigned char)sensor_pattern;
			
			linjesensor();
			
			datapaket[9] = (unsigned char)(viktat_utslag_linje>>24);	// 4 bytes av viktade datan, MSB Först
			datapaket[10] = (unsigned char)(viktat_utslag_linje>>16);
			datapaket[11] = (unsigned char)(viktat_utslag_linje>>8);
			datapaket[12] = (unsigned char)viktat_utslag_linje;
			
			datapaket[13] = (unsigned char)(tot_utslag_linje>>8);		// 2 bytes av totala datan, MSB Först
			datapaket[14] = (unsigned char)tot_utslag_linje;
			
			datapaket[15] = (unsigned char)(sensor_pattern >> 8);
			datapaket[16] = (unsigned char)sensor_pattern;
			
			crc_val = gencrc(datapaket, (size_t)17);
			for (uint8_t i = 0 ; i < 17 ; i++ )
			{
				UART0_Transmit(datapaket[i]);
			}
			success = 1;
			break;
		}
		case ULTALJUD:
		{
			uint8_t datapaket[5];
			datapaket[0] = 3;
			datapaket[1] = (unsigned char)(echo_svar_ultraljud>>24);	// 4 bytes av echo datan, MSB Först
			datapaket[2] = (unsigned char)(echo_svar_ultraljud>>16);
			datapaket[3] = (unsigned char)(echo_svar_ultraljud>>8);
			datapaket[4] = (unsigned char)echo_svar_ultraljud;
			
			crc_val = gencrc(datapaket, (size_t)5);
			for (uint8_t i = 0 ; i < 5 ; i++ )
			{
				UART0_Transmit(datapaket[i]);
			}
			success = 1;
			break;
		}
		case GYRO:
		{
			uint8_t datapaket[2];
			datapaket[0] = (unsigned char)z_msb;//OBS! SKA TOLKAS SOM SIGNED TILLSAMMANS MED NÄSTA BYTE
			datapaket[1] = (unsigned char)z_lsb;
			
			crc_val = gencrc(datapaket, (size_t)2);
			UART0_Transmit((uint8_t)2);									// säg vem som skickar
			for (uint8_t i = 0 ; i < 2 ; i++ )
			{
				UART0_Transmit(datapaket[i]);
			}
			success = 1;
			break;
		}
		default:
		break;
	}
	
	if (success == 1){
		UART0_Transmit(crc_val);
	}
}
void sensormodul_init()
{
	/**** UART ****/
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
	//
	// 	//set baud rate
	// 	UBRR0H = (unsigned char)(UBRR0_VAL>>8);
	// 	UBRR0L = (unsigned char)(UBRR0_VAL);
	//
	// 	UCSR0A = (1<<U2X0);							//Med dubble speed
	// 	//enabel resiver och transmitter
	// 	UCSR0B = (1<<RXEN0) | (1<<TXEN0);			// RXD0 och TXD0 aka PD0 och PD1
	// 	//sett frame format
	// 	UCSR0C =(1<<UCSZ01) | (1<<UCSZ00); // asynkront(UMSEL01/UMSEL00 = 0), 8 databitar per frame (=011), ingen parity(UPM01/UPM00 = 0), 1 stopbit
	
	/**** LINJE-SENSORN ****/
	
	// sätt utgångar för att skicka adress(4 bit) samt enable för signalerna
	DDRA = 0x1F;					// skena A
	DDRB = 0x1F;					// skena B

	DDRD = 0xFF;					// tillfällig utgång för att visa värdet
	
	/**** initiering av AD-omvandlaren ****/
	
	ADMUX = DEFAULT; //SKENA2;				// skriv till skena A först
	ADCSRA = (1<<ADEN) | (1<<ADPS2) | (1<<ADPS1) | (1<<ADPS0); //(1<<ADIE) om vi vill ha interrupt när omvandlingen är klar // div factor 128
	
	
	/**** ULTRALJUD-SENSORN ****/
	
	DDRC = 0x40;
	TCNT1 = 0x01FF;
	TCCR1B = (0<<CS12 |1<<CS11 |0<<CS10);
	
	
	
	/**** GYRO-SENSORN ****/
	
	// R = 1, W = 0;
	//TWBR = 0x24;  // div faktor 36
	//TWSR = (0<<TWPS1) | (0<<TWPS0); // PRESCALER 1
	//TWCR = (1<<TWEN);  // sätt pinnarna till i2c läge
	
	//START(START_STATUS_CODE);
	
	//TRANSMIT_ADDRESS_OR_DATA(SLA_ADDR_W, WRITE_MODE_STATUS_CODE);	//skicka address till gyro skrivläge
	//TRANSMIT_ADDRESS_OR_DATA(0x13, WM_RESIVED_DATA_ACK);// SKICKA ADDRESSEN till kontrollregistret(0x13)
	//TRANSMIT_ADDRESS_OR_DATA(0x0E, WM_RESIVED_DATA_ACK); // SÄTT DESSA UPPGIFTER I REGISTRET 100Hz + Active ? Ready(?)(0x0E)
	
	//STOP();
}
void linjesensor()
{
	viktat_utslag_linje = 0;				// global
	tot_utslag_linje = 0;					// global
	sensor_pattern = 0;
	
	uint8_t upper = 0;
	uint8_t lower = 0;
	
	if(ADMUX == SKENA1)				// skifta mellan skenorna
	{
		ADMUX = SKENA2;
	}
	else if ((ADMUX == SKENA2) | (ADMUX == DEFAULT))
	{
		ADMUX = SKENA1;
		
	}
	
	// i = 1 är den sensorn som sitter till höger om bilen (närmast ström switchen)
	for (uint8_t i = 1 ; i <= 11 ; i++ )	// itterera mellan sensornerna
	{
		// PORTA -> Skena1 -> främre skenan
		// PORTB -> Skena2 -> bakre  skenan
		if(ADMUX == SKENA1)					// välj vilken sensor samt enablea den
		{
			PORTA = (PORTA & 0xE0) | ((i & 0x0F) | 0x10);
			
		}
		else if ((ADMUX == SKENA2))
		{
			PORTB = (PORTB & 0xE0) | ((i & 0x0F) | 0x10);
			
		}
		_delay_us(30);						// "Vänta 20-40 us för att stabiliesera nya sensorn"
		ADCSRA |= (1<<ADSC);				// START CONVERSION, aka påbörja omvandling
		while (!(ADCSRA & (1<<ADIF)))
		{
			// vänta på att omvandlingen är klar
		}
		
		// ADCSRA |= (1 << ADIF);
		
		/* hantera resultatet */
		lower = ADCL;						// resultatet hamanr i ADCL(måste läsas först) och ADCH
		upper = ADCH;
		//uint16_t value = (upper << 8) | lower;
		uint16_t value = ((uint16_t)upper << 8) | lower;
		
		uint16_t result = ((lower) | (upper << 8));
		
		viktat_utslag_linje += (result * i);
		tot_utslag_linje += (result);
		
		// bestämma om en sensor är svart eller ej
		if (value > BLACK_TRESHOLD)
		{
			sensor_pattern |= (1 << (i - 1)); // skapa bitmönster som skickas till CROSSROAD_FINDER i raspberry Pi
		}
	}
	//res = (viktat_utslag_linje / tot_utslag_linje);
	//PORTD = (5.5 - res);
	//_delay_ms(1000);
}

void ultraljudsensor()
{
	unsigned int start = 0;
	unsigned int stop = 0;
	
	PORTC = (1<<PC6);			// Triggerpuls i 15us
	_delay_us(15);
	PORTC = (0<<PC6);			// fallande flank
	
	while(!(PINC & (1<<PC7)))	// väntar på start av echo-puls
	{
	}
	start = TCNT1;
	while((PINC & (1<<PC7)))			//  väntar på att echo-pulsen är klar
	{
	}
	stop = TCNT1;
	echo_svar_ultraljud = abs(stop - start); // high level time
	
	Send_values(ULTALJUD);
	
	// Beräkning som ska utföras på raspberry Pi
	// (echo_svar_ultraljud/2*10^6) * 34300 ) / 2 [cm]
	// (echo_svar_ultraljud/2*10^6) * 343 ) / 2   [m]
}

void gyroesensor()
{
	START(START_STATUS_CODE);										//skicka start

	TRANSMIT_ADDRESS_OR_DATA(SLA_ADDR_W, WRITE_MODE_STATUS_CODE);	//skicka address till gyro skrivläge
	TRANSMIT_ADDRESS_OR_DATA(Z_CORD_MSB, WM_RESIVED_DATA_ACK);		//säg att v vill prata med z kord
	
	START(REPEATED_START_STATUS_CODE);								//skicka repeated start
	
	TRANSMIT_ADDRESS_OR_DATA(SLA_ADDR_R, READ_MODE_STATUS_CODE);	//skicka addressen till gyro läsläge
	
	READ_DATA_WITH_ACK(&z_msb);										// läsa höga och låga biten(NACK efter andra biten)
	READ_DATA_WITH_NACK(&z_lsb);
	STOP();															// Stopsignal
	//_delay_ms(1000);
	//PORTD = z_lsb;
	//_delay_ms(1000);
	Send_values(GYRO);
}

/*TWBR = 72/2^TWPS = 36 */
/****  hjälpfunktioner för gyrosensorn ****/
void START(uint8_t stat_code)		// stat_code är koden för att se att start eller reapeated start fungerade korrekt
{
	TWCR = (1<<TWINT) |(1<<TWSTA)|(1<<TWEN); // TWSTA sätts till1 för att skicka en startbit, TWINT sätts till 1 för att cleara flaggorna
	while( !(TWCR & (1<<TWINT)) ) // VÄNTA PÅ ATT FLAGGAN SÄTTA
	{
	}
	
	if ((TWSR & 0xF8) != START_STATUS_CODE) // KOLLA ATT START MOTTOGS KORREKT
	{
		//ERROR();
	}
}

int UART0_Receive( void ) {
	/* Wait for data to be received */
	while ( !(UCSR0A & (1<<RXC0)) );
	/* Get and return received data from buffer */
	return UDR0;
}

void STOP()							// Avsluta samtalet
{
	TWCR = (1<<TWINT)|(1<<TWEN)|(1<<TWSTO);
}

void TRANSMIT_ADDRESS_OR_DATA(uint8_t addr, uint8_t R_W_status_code){
	TWDR = addr;
	TWCR= (1<<TWINT) |(1<<TWEN);  // SKICKA ADDRESSEN / DATA
	
	while (!(TWCR & (1<<TWINT))) // KOLLA ATT ADDRESSEN/ DATAN MOTTOGS KORREKT
	{
	}
	
	if ((TWSR & 0xF8) != R_W_status_code)
	{
		//ERROR(); skicka felmeddelande till raspberry
	}
}


void READ_DATA_WITH_ACK(uint8_t *res)		// SKICKAR MED PARAM SOM PEKARE
{
	TWCR = (1<<TWINT) |(1<<TWEA)|(1<<TWEN);
	while( !(TWCR & (1<<TWINT)) )
	{
	}
	if ((TWSR & 0xF8) != 0x50)
	{
		//ERROR();
		//PORTD = 0x00;
	}

	*res = TWDR;
}
void READ_DATA_WITH_NACK(uint8_t *res)	// SKICKAR MED PARAM SOM PEKARE
{
	TWCR = (1<<TWINT) |(1<<TWEN);
	while( !(TWCR & (1<<TWINT)) )
	{
	}
	if ((TWSR & 0xF8) != 0x58)
	{
		//ERROR();
		//PORTD = 0x00;
	}

	*res = TWDR;
}

void UART0_Transmit( unsigned char data ) {
	/* Wait for empty transmit buffer */
	while ( !( UCSR0A & (1<<UDRE0)));
	/* Put data into buffer, sends the data */
	UDR0 = data;
}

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
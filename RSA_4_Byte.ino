#include <LiquidCrystal.h>
#include <Arduino.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);

// RSA keys for 4-character chunks
// Need n > 256^4 = 4,294,967,296
// Using primes: p = 65537, q = 65539
// n = p * q = 4,295,098,843
// phi = (p-1)*(q-1) = 4,295,098,368
const uint64_t e = 65537ULL;
const uint64_t d = 65537ULL;  // Recalculate this value
const uint64_t n = 4295229443ULL;

// Modular multiplication without overflow for 64-bit numbers
uint64_t mulMod(uint64_t a, uint64_t b, uint64_t mod) {
  uint64_t result = 0;
  a %= mod;
  while (b > 0) {
    if (b & 1ULL) {
      result = (result + a) % mod;
    }
    a = (a * 2) % mod;
    b >>= 1;
  }
  return result;
}

// modular exponentiation using 64-bit intermediate arithmetic
uint64_t modExp(uint64_t base, uint64_t exp, uint64_t mod) {
  uint64_t result = 1;
  base %= mod;
  while (exp > 0) {
    if (exp & 1ULL) {
      result = mulMod(result, base, mod);
    }
    exp >>= 1;
    base = mulMod(base, base, mod);
  }
  return result;
}

void scrollText(String text, int row, int delayTime) {
  // If text fits on screen, just display it
  if (text.length() <= 16) {
    lcd.setCursor(0, row);
    lcd.print(text);
    // Pad with spaces to clear any remaining characters
    for (int i = text.length(); i < 16; i++) {
      lcd.print(" ");
    }
    delay(delayTime);
    return;
  }
  
  // Add spaces for smooth scrolling
  String scrollText = text + "    ";
  
  // Scroll the text
  for (int i = 0; i <= scrollText.length() - 16; i++) {
    lcd.setCursor(0, row);
    lcd.print(scrollText.substring(i, i + 16));
    delay(delayTime);
  }
}

void encryptDecryptBlock(char a, char b, char c, char d_char, String &decrypted, int blockNum, int totalBlocks) {
  // pack four chars into a 32-bit unsigned number safely
  uint64_t ua = (uint8_t)a;
  uint64_t ub = (uint8_t)b;
  uint64_t uc = (uint8_t)c;
  uint64_t ud = (uint8_t)d_char;
  uint64_t m = (ua << 24) | (ub << 16) | (uc << 8) | ud; // 0..4,294,967,295

  // Show block progress
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Block ");
  lcd.print(blockNum);
  lcd.print("/");
  lcd.print(totalBlocks);
  lcd.setCursor(0, 1);
  lcd.print("Chunk: ");
  if (a != '\0') lcd.print(a);
  if (b != '\0') lcd.print(b);
  if (c != '\0') lcd.print(c);
  if (d_char != '\0') lcd.print(d_char);
  delay(2000);

  // Show plaintext number
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Plain #:");
  lcd.setCursor(0, 1);
  lcd.print((unsigned long)m);
  delay(2000);

  // encrypt (use 64-bit intermediates; result fits in uint64_t)
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Encrypting...");
  uint64_t ciphertext = modExp(m, e, n);

  // Show ciphertext number
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Cipher #:");
  lcd.setCursor(0, 1);
  lcd.print((unsigned long)ciphertext);
  delay(2000);

  // decrypt
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Decrypting...");
  uint64_t dec = modExp(ciphertext, d, n);

  // Show decrypted number
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Decrypt #:");
  lcd.setCursor(0, 1);
  lcd.print((unsigned long)dec);
  delay(2000);

  char d1 = (char)((dec >> 24) & 0xFF);
  char d2 = (char)((dec >> 16) & 0xFF);
  char d3 = (char)((dec >> 8) & 0xFF);
  char d4 = (char)(dec & 0xFF);

  // Show decrypted chunk
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Decrypted:");
  lcd.setCursor(0, 1);
  if (d1 != '\0') lcd.print(d1);
  if (d2 != '\0') lcd.print(d2);
  if (d3 != '\0') lcd.print(d3);
  if (d4 != '\0') lcd.print(d4);
  delay(2000);

  // Build decrypted string
  if (d1 != '\0') decrypted += d1;
  if (d2 != '\0') decrypted += d2;
  if (d3 != '\0') decrypted += d3;
  if (d4 != '\0') decrypted += d4;
}

void setup() {
  Serial.begin(9600);
  lcd.begin(16, 2);
  lcd.print("RSA LCD Ready");
  delay(1200);
  lcd.clear();
  lcd.print("Type text...");
}

void loop() {
  static char buffer[128];
  static int index = 0;

  // read serial into buffer
  while (Serial.available()) {
    char ch = Serial.read();
    // ignore null chars
    if (ch == 0) continue;

    // treat newline or carriage return as "end of input"
    if (ch == '\n' || ch == '\r') {
      if (index == 0) continue; // ignore empty enter
      buffer[index] = '\0';

      // show brief status
      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("Encrypting...");
      delay(800);

      // Store the original message
      String originalMsg = String(buffer);
      String decryptedMsg = "";

      // Calculate total blocks
      int totalBlocks = (index + 3) / 4;

      // process four-character blocks
      int blockNum = 1;
      for (int i = 0; i < index; i += 4) {
        char a = buffer[i];
        char b = (i + 1 < index) ? buffer[i + 1] : '\0';
        char c = (i + 2 < index) ? buffer[i + 2] : '\0';
        char d_char = (i + 3 < index) ? buffer[i + 3] : '\0';
        encryptDecryptBlock(a, b, c, d_char, decryptedMsg, blockNum, totalBlocks);
        blockNum++;
      }

      // Display results with scrolling
      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("Original:");
      delay(1000);
      
      lcd.clear();
      scrollText(originalMsg, 0, 300);
      delay(500);

      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("Decrypted:");
      delay(1000);
      
      lcd.clear();
      scrollText(decryptedMsg, 0, 300);
      delay(500);

      lcd.clear();
      lcd.print("Done!");
      delay(800);

      // reset
      index = 0;
      lcd.clear();
      lcd.print("Type text...");
    } else {
      // accumulate character (print to Serial echo)
      if (index < (int)sizeof(buffer) - 1) {
        buffer[index++] = ch;
      }
    }
  }
}
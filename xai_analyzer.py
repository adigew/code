import re
from collections import defaultdict

class XAIAnalyzer:
    """
    Analyzes email text to identify which of Cialdini's principles of persuasion 
    are being used, providing a basis for an explainable AI (XAI) output.
    This version uses a rule-based approach with keyword matching in Turkish.
    """
    def __init__(self):
        """
        Initializes the analyzer with predefined keywords for each principle.
        """
        # Keywords are stemmed or in their common forms.
        # \b is used for whole word matching.
        self.principles_keywords = {
            "Otorite (Authority)": [
                r"\bresmi bildirim\b", r"\bdevlet dairesi\b", r"\bgüvenlik departmanı\b",
                r"\bbanka\b", r"\bpolis\b", r"\bilgi teknolojileri\b", r"\bit destek\b",
                r"\bhesap yöneticiniz\b", r"\bmerkez bankası\b", r"\byönetici\b",
                r"\bkurumumuz\b"
            ],
            "Kıtlık ve Aciliyet (Scarcity & Urgency)": [
                r"\bsınırlı süre\b", r"\bsona eriyor\b", r"\byalnızca \d+ saat\b", r"\bhemen\b",
                r"\bderhal\b", r"\bşimdi\b", r"\bdoğrulayın\b", r"\baskıya alındı\b",
                r"\bkapatılacak\b", r"\bsona erecek\b", r"\bacele edin\b", r"\bsınırlı sayıda\b",
                r"\bfırsatı kaçırmayın\b"
            ],
            "Beğeni (Liking)": [
                r"\btebrikler\b", r"\bkazandınız\b", r"\bödülünüz\b", r"\bşanslı kişilerden\b",
                r"\barkadaşınızdan\b", r"\btavsiye\b", r"\btanışıyor olabilirsiniz\b"
            ],
            "Toplumsal Kanıt (Social Proof)": [
                r"\bdiğer kullanıcılar\b", r"\bbinlerce kişi\b", r"\bherkesin konuştuğu\b",
                r"\ben popüler\b", r"\bkatılımcılarımızın\b", r"\bçoğu insan\b"
            ],
            "Tutarlılık (Consistency)": [
                r"\büyeliğinizi tamamlayın\b", r"\bişlemi bitirin\b", r"\bbir adım kaldı\b",
                r"\bkaydınızı onaylayın\b", r"\bbaşvurunuzu tamamlamak\b"
            ],
            "Karşılıkta Bulunma (Reciprocity)": [
                r"\bsize özel hediye\b", r"\bücretsiz rapor\b", r"\bbizden bir jest\b",
                r"\bdanışmanlık hediye\b", r"\bmasrafı bizden\b", r"\bkarşılıksız\b"
            ]
        }

    def analyze_text(self, email_text: str) -> list:
        """
        Analyzes the email text and returns a list of detected principles.

        Args:
            email_text (str): The full content of the email.

        Returns:
            list: A unique list of principle names that were detected.
        """
        if not isinstance(email_text, str):
            return []
            
        detected_principles = set()
        lower_text = email_text.lower()

        for principle, keywords in self.principles_keywords.items():
            for keyword_pattern in keywords:
                if re.search(keyword_pattern, lower_text):
                    detected_principles.add(principle)
                    break # Move to the next principle once one keyword matches
        
        return list(detected_principles)

    def generate_explanation(self, email_text: str) -> str:
        """
        Analyzes the text and generates a user-friendly explanation string.

        Args:
            email_text (str): The full content of the email.

        Returns:
            str: A human-readable explanation of why the email might be phishing.
        """
        detected_principles = self.analyze_text(email_text)

        if not detected_principles:
            return "Bu e-postada bilinen ikna taktikleri tespit edilemedi, ancak yine de dikkatli olunmalıdır."

        explanation = "Bu e-posta, aşağıdaki psikolojik ikna taktiklerini kullandığı için şüpheli olabilir:\n"
        for i, principle in enumerate(detected_principles):
            explanation += f"- **{principle}**: Metin içerisinde, sizi etkilemek amacıyla bu prensiple ilişkili anahtar kelimeler bulunmuştur.\n"
        
        return explanation.strip()


# --- Example Usage ---
if __name__ == "__main__":
    analyzer = XAIAnalyzer()

    # Example 1: Authority and Urgency
    sample_email_1 = """
    Konu: Merkez Bankası Hesabınız Askıya Alındı! 
    
    Sayın Kullanıcı,
    
    Güvenlik departmanımız, hesabınızda şüpheli bir işlem tespit etmiştir. Hesabınızın güvenliği için derhal doğrulama yapmanız gerekmektedir. Aksi takdirde hesabınız 24 saat içinde kalıcı olarak kapatılacaktır. Lütfen şimdi aşağıdaki linke tıklayın.
    """
    print("--- Analiz 1 ---")
    explanation_1 = analyzer.generate_explanation(sample_email_1)
    print(explanation_1)
    print("-" * 20)

    # Example 2: Reciprocity and Liking
    sample_email_2 = """
    Konu: Tebrikler! Size özel hediye çeki kazandınız!
    
    Merhaba,
    
    Yaptığınız son alışverişe teşekkür olarak bizden bir jest! Size özel 250 TL değerinde hediye çeki kazandınız. Ödülünüzü almak için hemen tıklayın.
    """
    print("\n--- Analiz 2 ---")
    explanation_2 = analyzer.generate_explanation(sample_email_2)
    print(explanation_2)
    print("-" * 20)

    # Example 3: No obvious principles
    sample_email_3 = """
    Merhaba,
    
    Yarınki toplantı saat 10:00'a alınmıştır. Lütfen ajandanızı güncelleyin.
    
    İyi çalışmalar.
    """
    print("\n--- Analiz 3 ---")
    explanation_3 = analyzer.generate_explanation(sample_email_3)
    print(explanation_3)
    print("-" * 20)


from django import template
import re

register = template.Library()

BAD_WORDS = ['редиска', 'дурак', 'глупый', 'плохой']


@register.filter(name='censor')
def censor(value):
    if not isinstance(value, str):
        raise ValueError('Фильтр censor может применяться только к строкам')
    
    words = value.split()
    censored_words = []
    
    for word in words:
        clean_word = re.sub(r'[^\w]', '', word.lower())
        if clean_word in BAD_WORDS:
            censored = word[0] + '*' * (len(word) - 1)
            censored_words.append(censored)
        else:
            censored_words.append(word)
    
    return ' '.join(censored_words)

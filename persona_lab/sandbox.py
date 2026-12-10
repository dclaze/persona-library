"""A deterministic fictional storefront; actions never touch a real website."""
PAGES = {
    'browse': {'observation':'You are browsing a fictional store. An item looks promising, but price, reviews and return terms need checking.',
        'choices':['compare prices','read reviews','check returns'],
        'next':{'compare prices':'decision','read reviews':'decision','check returns':'decision'}},
    'decision': {'observation':'The fictional product page has shipping information and a save button. You may leave without saving.',
        'choices':['check shipping','save item','leave site'],
        'next':{'check shipping':'last','save item':'saved','leave site':'left'}},
    'last': {'observation':'Shipping is shown. Save this item for later or leave the fictional store.',
        'choices':['save item','leave site'], 'next':{'save item':'saved','leave site':'left'}}
}

def run(persona_id, policy, steps=3):
    page = 'browse'; trace = []
    for i in range(steps):
        if page not in PAGES: break
        state = PAGES[page]
        row = {'persona_id':persona_id,'scenario_id':page,'observation':state['observation'],'choices':state['choices']}
        probabilities = policy.probabilities(row)
        from .benchmark import check_probs
        check_probs(state['choices'], probabilities)
        action = max(state['choices'], key=lambda c: probabilities[c])
        next_page = state['next'][action]
        trace.append({'step':i+1,'page':page,'observation':state['observation'],'choices':state['choices'], 'probabilities':probabilities,'action':action,'next':next_page})
        page = next_page
    return {'environment':'fictional in-memory store; no network or purchase', 'persona_id':persona_id,
            'outcome':page, 'saved':page=='saved', 'trace':trace,
            'interpretation':'A runnable simulation trace, not evidence of how a real person would behave.'}

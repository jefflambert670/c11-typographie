from lesson_insert import INSERT_SIGN
from lesson_words import WORD_SIGN,DELETE_WORD_SIGN


def make_content(a, letter_sign, delete_sign):
    letter_sign=letter_sign.replace('class="c11-trace"','class="c11-quiz-sign"')
    insert=INSERT_SIGN.replace('class="c11-insert-sign"','class="c11-insert-sign study-insert-mark"')

    def scene(text,margin,label,status='Épreuve annotée'):
        return f'<div class="study-scene" role="img" aria-label="{label}"><div class="study-status">{status}</div><div class="study-grid" aria-hidden="true"><p class="study-text">{text}</p><aside class="study-margin"><span class="study-margin-label">Marge</span><div class="study-annotation">{margin}</div></aside></div></div>'

    def space_scene(kind='add',stage=2,left=None,right=None,symbol=None):
        if kind=='join':
            left=left or 'Je dis bon';right=right or 'jour.'
            gap='' if stage==3 else ' '
            mark=a['join'].replace('class="source-join"','class="source-join study-join-mark"') if stage in (1,2) else ''
            text=left+f'<span class="study-gap">{gap}{mark}</span>'+right
            margin=a['join'] if stage==2 else ''
            label=f'{left}{gap}{right} '+('Le signe joindre entoure l’espace à supprimer. Le même signe est dans la marge.' if stage==2 else '')
        else:
            left=left or 'Le';right=right or 'chat dort.';symbol=symbol or 'hash'
            gap=({'fine':'\u202f','nbsp':'\u00a0'}.get(symbol,' ')) if stage==3 else ''
            text=left+f'<span class="study-gap">{gap}{insert if stage in (1,2) else ""}</span>'+right
            margin=INSERT_SIGN+a[symbol] if stage==2 else ''
            label=f'{left}{gap}{right} '+('Le signe d’insertion se trouve entre les deux parties. La marge précise '+{'fine':'une espace fine, par un carré avec un X.','nbsp':'une espace insécable, par un carré avec un dièse.','hash':'une espace sécable, par un dièse.'}[symbol] if stage==2 else '')
        return scene(text,margin,label,'Texte corrigé' if stage==3 else 'Épreuve annotée' if stage==2 else 'Texte à corriger')

    def label(kind):
        return f'<img class="source-label" src="{a["labels"][kind]}" alt="" aria-hidden="true">'

    def format_scene(kind,word=None,stage=2,prefix=None,suffix=None):
        defaults={'caps':('paris','Nous visiterons '),'italic':('Roméo et Juliette','La troupe répète la pièce '),'bold':('important','C’est '),'lower':('Chat','Le '),'roman':('clair','Le message est ')}
        word=word or defaults[kind][0];prefix=defaults[kind][1] if prefix is None else prefix
        suffix={'caps':' en juin.','lower':' dort.'}.get(kind,'.') if suffix is None else suffix
        content=word
        if kind=='roman' and stage!=3: content=f'<em>{word}</em>'
        if stage==3:
            if kind=='caps': content=word[0].upper()+word[1:]
            elif kind=='lower': content=word.lower()
            elif kind=='italic': content=f'<em>{word}</em>'
            elif kind=='bold': content=f'<strong>{word}</strong>'
        if stage in (1,2):
            if kind=='lower':
                mark=a['lower'].replace('class="source-lower"','class="source-lower study-lower-mark"')
                content=f'<span class="study-first">{word[0]}{mark}</span>'+word[1:]
            elif kind=='caps':
                content=f'<span class="study-first">{word[0]}{a[kind]}</span>'+word[1:]
            else: content+=a[kind]
        text=prefix+f'<span class="study-styled-word {"study-result" if stage==3 else ""}">{content}</span>'+suffix
        action={'caps':'capitales','italic':'italique','bold':'gras','lower':'bas-de-casse, ou minuscules','roman':'romain, en caractères droits'}[kind]
        readable={'caps':word[0].upper()+word[1:],'lower':word.lower()}.get(kind,word) if stage==3 else word
        return scene(text,label(kind) if stage==2 else '',f'{prefix}{readable}{suffix} '+('Mise en '+action+' demandée dans la marge.' if stage==2 else ''),'Texte corrigé' if stage==3 else 'Épreuve annotée' if stage==2 else 'Texte à modifier')

    def small_card(title,text,visual,result):
        return f'<article class="study-card"><h3>{title}</h3><p>{text}</p>{visual}<p class="study-card-result">Résultat : {result}</p></article>'

    spaces_cards='<div class="study-cards">'+small_card('Espace fine','Le carré avec un X indique une espace fine insécable. Le blanc est étroit et les deux mots restent sur la même ligne.',space_scene(left='Deux',right='mots',symbol='fine'),'Deux\u202fmots')+small_card('Espace insécable','Le carré avec un dièse indique une espace qui garde les deux éléments sur la même ligne.',space_scene(left='10',right='kg',symbol='nbsp'),'10\u00a0kg')+'</div>'
    spaces_questions=[
        dict(q='Que signifie ce carré avec un X?',visual=scene(a['fine'],'','Carré contenant un X, extrait du PDF.'),a=['Une espace insécable','Une espace fine','Un mot à enlever'],ok=1,why='Le carré avec un X indique une espace fine insécable. Elle est étroite et garde les deux éléments sur la même ligne.',hints=['L’espace insécable est représentée ici par un carré avec un dièse.','','Ce signe désigne une espace, pas un enlèvement de mot.']),
        dict(q='Que demande ce carré avec un dièse?',visual=scene(a['nbsp'],'','Carré contenant un dièse, extrait du PDF.'),a=['Une espace insécable','Une espace fine','Une mise en gras'],ok=0,why='Le carré avec un dièse indique une espace insécable. Les éléments qu’elle sépare restent sur la même ligne.',hints=['','L’espace fine utilise le carré avec un X.','Le signe du gras est un soulignement ondulé accompagné de « gr. » dans la marge.']),
        dict(q='Quelle correction demande cette annotation?',visual=space_scene(),a=['Remplacer le c de « chat »','Ajouter une espace après « dort »','Ajouter une espace entre « Le » et « chat »'],ok=2,why='Le signe d’insertion indique l’endroit de l’ajout. Le dièse dans la marge désigne l’espace à insérer.',hints=['Aucune lettre n’est barrée. Le signe se place entre les deux parties.','Observe l’endroit marqué, avant « chat ».','']),
        dict(q='Quel texte obtient-on en appliquant le signe joindre?',visual=space_scene('join'),a=['Je dis bonjour.','Je dis bon jour.','Je dis bondjour.'],ok=0,why='Le signe joindre demande de supprimer l’espace entre « bon » et « jour ».',hints=['','L’espace est encore présente dans cette proposition.','La correction ne demande pas d’ajouter de lettre.']),
        dict(q='Quelle annotation demande d’ajouter une espace insécable entre « 10 » et « kg »?',visual=space_scene(left='10',right='kg',stage=1),a=['Insertion d’une espace courante','Insertion d’une espace fine','Insertion d’une espace insécable'],annotations=[INSERT_SIGN+a['hash'],INSERT_SIGN+a['fine'],INSERT_SIGN+a['nbsp']],ok=2,why='On reprend le signe d’insertion, suivi du carré avec un dièse qui précise le type d’espace.',hints=['Le dièse seul indique l’espace courante.','Le carré avec un X indique une espace fine.','']),
        dict(q='Applique la méthode à cette nouvelle phrase.',visual=space_scene(left='Il',right='va bien.'),a=['Ilv a bien.','Il va bien.','Ilva bien.'],ok=1,why='L’espace s’ajoute à l’endroit marqué, entre « Il » et « va ».',hints=['Le signe est placé après « Il », et non après le v.','','L’espace demandée n’a pas été ajoutée.'])
    ]
    spaces={'id':'spaces','number':4,'title':'Espaces','intro':'En typographie, on dit une espace pour parler du blanc entre les mots. Observe comment ajouter ce blanc ou l’enlever. Tu verras aussi les signes de l’espace fine et de l’espace insécable.','cases':[
        dict(id='add',name='Ajouter une espace sécable',scenes=[space_scene(stage=i) for i in range(4)],steps=[['Repérer l’endroit','Dans « Lechat dort. », il manque une espace entre « Le » et « chat ».'],['Marquer l’ajout','On place le signe d’insertion entre « Le » et « chat ».'],['Préciser la correction dans la marge','Dans la marge, recopie le signe d’insertion, puis ajoute le dièse (#). Ce signe demande une espace sécable : le blanc habituel entre les mots, où le texte peut passer à la ligne.'],['Lire le résultat','On obtient « Le chat dort. ». Le signe d’insertion et le dièse ne font pas partie du texte final.']]),
        dict(id='join',name='Joindre',scenes=[space_scene('join',stage=i) for i in range(4)],steps=[['Repérer l’espace à enlever','On veut réunir « bon » et « jour » pour écrire « bonjour ».'],['Marquer le rapprochement','On place le signe joindre autour de l’espace à supprimer.'],['Reprendre le signe dans la marge','Le même signe dans la marge demande de joindre les deux parties.'],['Lire le résultat','L’espace a été enlevée : « Je dis bonjour. ».']])
    ],'cardsTitle':'Deux autres espaces à reconnaître','cards':spaces_cards,'questions':spaces_questions,'quizIntro':'Six questions sur les espaces courantes, fines et insécables, puis sur le signe joindre.','previous':'words','next':'format','source':'Page 1 : espace sécable, espace fine, espace insécable et joindre. Les deux symboles retenus sont le carré avec un X et le carré avec un dièse.'}

    forms_cards='<div class="study-cards">'+small_card('Bas-de-casse : bdc','Bas-de-casse signifie minuscules. Ici, il faut changer seulement le C en c.',format_scene('lower'),'Le chat dort.')+small_card('Romain : rom.','Cette mention demande des caractères droits. Ici, le mot est d’abord en italique.',format_scene('roman'),'Le message est clair.')+'</div>'
    forms_questions=[
        dict(q='Quelle forme du nom demande cette annotation?',visual=format_scene('caps'),a=['PARIS','Paris','paris'],ok=1,why='Les trois traits visent seulement le p. Le nom Paris prend une capitale initiale.',hints=['Les autres lettres ne sont pas soulignées.','','Le p doit passer en capitale.']),
        dict(q='Quelle mise en forme est demandée pour le titre du roman?',visual=format_scene('italic',word='Le Petit Prince',prefix='Le club de lecture a choisi le roman '),a=['Le gras','L’italique','Les capitales'],ok=1,why='Le soulignement simple et la mention « ital. » dans la marge demandent l’italique.',hints=['Le gras utilise le soulignement ondulé et la mention « gr. ».','','Les capitales utilisent trois traits et « cap. ».']),
        dict(q='Choisis le résultat qui correspond à la marge.',visual=format_scene('bold'),a=['En italique','En romain maigre','En gras'],examples=['<em>important</em>','important','<strong>important</strong>'],ok=2,why='Le soulignement ondulé et « gr. » demandent le gras.',hints=['La marge indique « gr. », et non « ital. ».','La correction demande un mot en gras.','']),
        dict(q='Que devient ce mot après la consigne bdc?',visual=format_scene('lower'),a=['CHAT','Chat','chat'],ok=2,why='« bdc » signifie bas-de-casse, c’est-à-dire minuscules. Le C devient c.',hints=['Cette proposition met le mot en capitales.','Le C est encore une capitale.','']),
        dict(q='Quel résultat correspond à la consigne rom.?',visual=format_scene('roman'),a=['Garder le mot en italique','Mettre le mot en caractères droits','Mettre le mot en capitales'],examples=['<em>clair</em>','clair','CLAIR'],ok=1,why='« rom. » demande une mise en romain, avec des caractères droits.',hints=['La correction demande de quitter l’italique.','','rom. demande des caractères droits. Il ne demande pas de changer les majuscules ou les minuscules.']),
        dict(q='Applique la consigne à ce nom de ville.',visual=format_scene('caps',word='montréal',prefix='Le train pour ',suffix=' part à midi.'),a=['MONTRÉAL','montréal','Montréal'],ok=2,why='Seul le m est souligné. On écrit Montréal.',hints=['Les autres lettres restent en minuscules.','Le m doit passer en capitale.','']),
    ]
    forms={'id':'format','number':5,'title':'Mise en forme','intro':'Observe cinq façons de présenter les lettres : capitales, minuscules, italique, romain et gras. Une capitale est une lettre comme A; une minuscule, comme a. L’italique est incliné, le romain est droit et le gras est plus épais. Apprends d’abord à lire les signes qui demandent ces changements.','cases':[
        dict(id='caps',name='Capitales',scenes=[format_scene('caps',stage=i) for i in range(4)],steps=[['Lire la demande','Paris est un nom de ville. Seule sa première lettre doit être en capitale.'],['Marquer le texte','On trace le signe des capitales sous le p seulement.'],['Indiquer la consigne dans la marge','Dans la marge, cap. entouré d’un cercle demande une capitale pour la lettre marquée.'],['Lire le résultat','On écrit Paris avec un P majuscule. Les autres lettres restent en minuscules.']]),
        dict(id='italic',name='Italique',scenes=[format_scene('italic',stage=i) for i in range(4)],steps=[['Lire la demande','Roméo et Juliette est le titre de la pièce. On le met en italique.'],['Marquer le texte','On souligne tout le titre d’un trait simple.'],['Indiquer la consigne dans la marge','Dans la marge, ital. entouré d’un cercle demande des caractères inclinés : l’italique.'],['Lire le résultat','Tout le titre est en caractères inclinés. L’indication écrite dans la marge ne fait pas partie du texte final.']]),
        dict(id='bold',name='Gras',scenes=[format_scene('bold',stage=i) for i in range(4)],steps=[['Lire la demande','On veut mettre le mot « important » en gras.'],['Marquer le texte','On utilise le trait ondulé, en forme de petites vagues, pour souligner le mot.'],['Indiquer la consigne dans la marge','La mention « gr. » encerclée demande le gras.'],['Lire le résultat','Le mot est maintenant en gras.']])
    ],'cardsTitle':'Deux indications à reconnaître aussi','cards':forms_cards,'questions':forms_questions,'quizIntro':'Six questions sur les cinq indications présentées dans cette leçon.','previous':'spaces','next':'review','source':'Page 2 : capitales, bas-de-casse, italique, gras et romain. Les mentions marginales encerclées sont des extraits du PDF, sans reconstruction de leur lettrage.'}

    def review_letter(before,letter,after,correction=None,remove=False):
        mark=letter_sign.replace('class="c11-quiz-sign"','class="c11-quiz-sign c11-overletter"')
        text=before+f'<span class="c11-exercise-letter">{letter}{mark}</span>'+after
        return scene(text,delete_sign if remove else letter_sign+f'<span>{correction}</span>',before+letter+after+' La lettre marquée est à '+('enlever.' if remove else f'remplacer par {correction}.'))
    def review_word(before,word,after,new=None,remove=False):
        mark=WORD_SIGN.replace('class="c11-word-sign"','class="c11-word-sign l4-static-word"')
        return scene(before+f'<span class="l4-target">{word}{mark}</span>'+after,DELETE_WORD_SIGN if remove else WORD_SIGN+f'<span>{new}</span>',before+word+after+' Le mot marqué est à '+('enlever.' if remove else f'remplacer par {new}.'))
    review_questions=[
        dict(topic='Lettres',lesson='letters',q='Quelle correction cette annotation demande-t-elle?',visual=review_letter('La t','e','te tourne.',correction='ê'),a=['Enlever le e','Remplacer le e par ê','Ajouter ê après le e'],ok=1,why='La marge donne ê comme lettre de remplacement. On écrit « La tête tourne. ».',hints=['La marge contient une lettre de remplacement.','','Le ê remplace le e, il ne s’ajoute pas après.']),
        dict(topic='Lettres',lesson='letters',q='Quel texte obtient-on après cet enlèvement?',visual=review_letter('La pom','m','me tombe.',remove=True),a=['La pomme tombe.','La pome tombe.','La pommme tombe.'],ok=0,why='On enlève seulement le m marqué. Il reste deux m dans « pomme ».',hints=['','Cette proposition enlève un m de trop.','Le m marqué est encore présent.']),
        dict(topic='Mots',lesson='words',q='Applique la correction au mot entier.',visual=review_word('Le ','lapin',' saute.',new='chien'),a=['Le lapin chien saute.','Le saute.','Le chien saute.'],ok=2,why='Le mot « chien » dans la marge remplace « lapin ».',hints=['Le mot donné dans la marge est un remplacement.','Il faut écrire le mot indiqué dans la marge.','']),
        dict(topic='Mots',lesson='words',q='Quel texte reste après cet enlèvement?',visual=review_word('La porte ','porte',' est fermée.',remove=True),a=['La porte porte est fermée.','La porte est fermée.','La est fermée.'],ok=1,why='Le deuxième mot « porte » est marqué. Enlève seulement celui-là.',hints=['Le mot répété est encore présent.','','Le premier mot « porte » n’est pas marqué : il doit rester.']),
        dict(topic='Espaces',lesson='spaces',q='Quelle espace cette annotation demande-t-elle?',visual=space_scene(left='10',right='kg',symbol='nbsp'),a=['Une espace fine','Une espace courante','Une espace insécable'],ok=2,why='Le carré avec un dièse désigne l’espace insécable.',hints=['L’espace fine utilise le carré avec un X.','L’espace courante est indiquée par le dièse seul.','']),
        dict(topic='Espaces',lesson='spaces',q='Quel texte correspond au signe joindre?',visual=space_scene('join',left='Elle vient tou',right='jours.'),a=['Elle vient toujours.','Elle vient tou jours.','Elle vient tous jours.'],ok=0,why='On enlève l’espace marquée pour joindre « tou » et « jours ».',hints=['','L’espace doit disparaître.','Aucune lettre à ajouter n’est indiquée.']),
        dict(topic='Mise en forme',lesson='format',q='Comment le titre du roman doit-il être composé?',visual=format_scene('italic',word='Alice au pays des merveilles',prefix='La bibliothèque présente le roman '),a=['En gras','En italique','En capitales'],examples=['<strong>Alice au pays des merveilles</strong>','<em>Alice au pays des merveilles</em>','ALICE AU PAYS DES MERVEILLES'],ok=1,why='La marge indique « ital. » : le titre passe en italique.',hints=['La marge ne demande pas « gr. ».','','La mention demandée est « ital. ».']),
        dict(topic='Mise en forme',lesson='format',q='Choisis la forme demandée par l’annotation.',visual=format_scene('caps',word='québec',prefix='La rencontre aura lieu à '),a=['QUÉBEC','québec','Québec'],ok=2,why='Les trois traits visent seulement le q. On écrit Québec.',hints=['Les autres lettres restent en minuscules.','Le q doit passer en capitale.','']),
    ]
    return spaces,forms,review_questions

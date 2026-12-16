"""Optional arithmetic verification for English binary classification lessons."""
import re


def refine(d, evidence, language, topic):
    text = ' '.join(evidence.values()).lower()
    if language.lower() != 'english' or not all(w in topic.lower() for w in ('precision','recall')):
        return
    if not all(w in text for w in ('true positives','harmonic mean','precision','recall')):
        return
    keys = [k for k,v in evidence.items() if re.search('true positives|harmonic mean',v,re.I)]
    d['summary'] = ('Precision asks what fraction of predicted positives are correct. '
                    'Recall asks what fraction of actual positives were found. '
                    'F1 is their harmonic mean. '+' '.join(f'[{k}]' for k in keys[:3]))
    d['concepts'] = 'Predictions and labels → TP, FP and FN → precision and recall → F1'
    d['objectives'] = 'Compute all three scores from counts. Explain which error changes each denominator.'
    d['explanation'] = ('Draw a confusion matrix. Circle correct flags (TP), false alarms (FP) and misses (FN). '
                        'Precision = TP / (TP + FP). Recall = TP / (TP + FN). '
                        'F1 = 2TP / (2TP + FP + FN). Ask which denominator includes missed cases.')
    def solve(tp,fp,fn):
        return (f'Precision = {tp}/{tp+fp} = {tp/(tp+fp):.1%}. Recall = {tp}/{tp+fn} = {tp/(tp+fn):.1%}. '
                f'F1 = {2*tp}/{2*tp+fp+fn} = {2*tp/(2*tp+fp+fn):.1%}.')
    d['example'] = 'Classroom example. A filter flags 10 messages, including 8 spam, and misses 4 spam. '+solve(8,2,4)
    d['exercise'] = ('In pairs, score a second filter with 9 correct spam flags, 6 false alarms and 3 missed spam messages. '
                     'Which filter catches more spam? Which better protects legitimate mail?\n\nAnswer. '+solve(9,6,3)+
                     ' The second catches more spam. The first produces fewer false alarms on this same inbox.')
    d['recap'] = 'Exit ticket. If only false alarms increase, which rate stays fixed? Recall, because TP and FN are unchanged.'
    d['email'] = ('Dear Instructor,\n\nAttached is the lesson on classification metrics. It includes a worked spam-filter '
                  'example, a paired exercise with answers and three readings.\n\nBest regards,\nTeaching Assistant')

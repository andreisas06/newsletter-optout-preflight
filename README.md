# Newsletter opt-out preflight

An offline, read-only CSV check for a rollback. A subscriber who opts out after a platform switch must not slip back into the candidate list just because an old export marked them active. This check compares a candidate list against both the prior suppression list and newly recorded opt-outs. It prints counts and changes nothing.

```sh
python3 preflight.py --candidates examples/candidates.csv --prior examples/prior.csv --new examples/new.csv
python3 preflight.py --candidates examples/verified.csv --prior examples/prior.csv --new examples/new.csv
python3 -m unittest -v
```

The first example stops with exit code 1: three candidates, one fresh opt-out, two remaining after known suppressions. The second passes this narrow check. Exit 2 means malformed or unreadable input. The fixtures are synthetic and use reserved domains.

Use one affected audience per check. Before starting, make sure the candidate CSV was prepared from a list with independently verified sending permission. Include all relevant do-not-send statuses in your suppression inputs. The checker cannot determine consent, whether your exports are current or complete, vendor state, automation behavior or when it is safe to resume sends. It never writes an import file or contacts a vendor. Keep real exports out of version control.

On Mailchimp, apply suppression per audience. Use bulk unsubscribe for opted-out addresses that are currently subscribed; a suppression import is for adding missing contacts as Unsubscribed and does not change already subscribed contacts. Reconcile queues and automations in the product separately.

- [Newsletter Switch Guide synthetic migration evidence](https://newsletterswitch.eu/migration/#fixture)
- [MailerLite export instructions](https://www.mailerlite.com/help/how-to-export-subscribers)
- [Mailchimp suppression import](https://mailchimp.com/help/import-suppression-lists/)

"""Decide anonymous access from the documented Block Public Access rules. This file does not call Moto."""


def public_decision(order, policy_public, block_public_policy, restrict_public_buckets):
    if order == 'flag-then-policy' and block_public_policy and policy_public:
        return 'refused'
    if not policy_public:
        return 'private'
    if restrict_public_buckets:
        return 'refused'
    return 'allowed'


def main():
    cases = [
        ('policy first, then Block Public Policy on, Restrict Public Buckets off',
         'policy-then-flag', True, True, False),
        ('Block Public Policy first, then the public policy',
         'flag-then-policy', True, True, False),
    ]
    for label, order, public, block, restrict in cases:
        print(label + ': ' + public_decision(order, public, block, restrict))


if __name__ == '__main__':
    main()

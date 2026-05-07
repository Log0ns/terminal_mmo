import os
import socket
import threading
import sqlite3
import sys
import hashlib
import json
import time
import random

PORT = 5000
DB_FILE = "mmo.db"

PLAYER_MAX_HP = 50
PLAYER_BASE_ATK = 2
PLAYER_BASE_DEF = 0
NPC_RESPAWN_DELAY = 60
BASE_XP_TO_LEVEL = 50

ADMINS = {"admin"}

# ── World Definition ──

VERSES = {
    "attack": [
        ("2 Corinthians 5:17", "Therefore, if anyone is in Christ, he is a new creation. The old has passed away; behold, the new has come."),
        ("Galatians 2:20", "I have been crucified with Christ. It is no longer I who live, but Christ who lives in me. And the life I now live in the flesh I live by faith in the Son of God, who loved me and gave himself for me."),
        ("Romans 12:1", "I appeal to you therefore, brothers, by the mercies of God, to present your bodies as a living sacrifice, holy and acceptable to God, which is your spiritual worship."),
        ("John 14:21", "Whoever has my commandments and keeps them, he it is who loves me. And he who loves me will be loved by my Father, and I will love him and manifest myself to him."),
        ("2 Timothy 3:16", "All Scripture is breathed out by God and profitable for teaching, for reproof, for correction, and for training in righteousness,"),
        ("Joshua 1:8", "This Book of the Law shall not depart from your mouth, but you shall meditate on it day and night, so that you may be careful to do according to all that is written in it. For then you will make your way prosperous, and then you will have good success."),
        ("John 15:7", "If you abide in me, and my words abide in you, ask whatever you wish, and it will be done for you."),
        ("Philippians 4:6 - 7", "do not be anxious about anything, but in everything by prayer and supplication with thanksgiving let your requests be made known to God. And the peace of God, which surpasses all understanding, will guard your hearts and your minds in Christ Jesus."),
        ("1 John 1:3", "that which we have seen and heard we proclaim also to you, so that you too may have fellowship with us; and indeed our fellowship is with the Father and with his Son Jesus Christ."),
        ("Hebrews 10:24 - 25", "And let us consider how to stir up one another to love and good works, not neglecting to meet together, as is the habit of some, but encouraging one another, and all the more as you see the Day drawing near."),
        ("Romans 1:16", "For I am not ashamed of the gospel, for it is the power of God for salvation to everyone who believes, to the Jew first and also to the Greek."),
        ("Romans 3:23 - 26", "for all have sinned and fall short of the glory of God, and are justified by his grace as a gift, through the redemption that is in Christ Jesus, whom God put forward as a propitiation by his blood, to be received by faith. This was to show God's righteousness, because in his divine forbearance he had passed over former sins. It was to show his righteousness at the present time, so that he might be just and the justifier of the one who has faith in Jesus."),
        ("Isaiah 53:6", "All we like sheep have gone astray; we have turned - every one - to his own way; and the LORD has laid on him the iniquity of us all."),
        ("Romans 6:23", "For the wages of sin is death, but the free gift of God is eternal life in Christ Jesus our Lord."),
        ("Hebrews 9:27", "And just as it is appointed for man to die once, and after that comes judgment,"),
        ("Romans 5:8 - 9", "but God shows his love for us in that while we were still sinners, Christ died for us. Since, therefore, we have now been justified by his blood, much more shall we be saved by him from the wrath of God."),
        ("1 Peter 3:18", "For Christ also suffered once for sins, the righteous for the unrighteous, that he might bring us to God, being put to death in the flesh but made alive in the spirit,"),
        ("Ephesians 2:8 - 9", "For by grace you have been saved through faith. And this is not your own doing; it is the gift of God, not a result of works, so that no one may boast."),
        ("Titus 3:5", "he saved us, not because of works done by us in righteousness, but according to his own mercy, by the washing of regeneration and renewal of the Holy Spirit,"),
        ("John 1:12", "But to all who did receive him, who believed in his name, he gave the right to become children of God,"),
        ("Revelation 3:20", "Behold, I stand at the door and knock. If anyone hears my voice and opens the door, I will come in to him and eat with him, and he with me."),
        ("1 John 5:13", "I write these things to you who believe in the name of the Son of God, that you may know that you have eternal life."),
        ("John 5:24", "Truly, truly, I say to you, whoever hears my word and believes him who sent me has eternal life. He does not come into judgment, but has passed from death to life."),
        ("1 Corinthians 3:16", "Do you not know that you are God's temple and that God's Spirit dwells in you?"),
        ("1 Corinthians 2:12", "Now we have received not the spirit of the world, but the Spirit who is from God, that we might understand the things freely given us by God."),
        ("Isaiah 41:10", "fear not, for I am with you; be not dismayed, for I am your God; I will strengthen you, I will help you, I will uphold you with my righteous right hand."),
        ("Philippians 4:13", "I can do all things through him who strengthens me."),
        ("Lamentations 3:22 - 23", "The steadfast love of the LORD never ceases; his mercies never come to an end; they are new every morning; great is your faithfulness."),
        ("Numbers 23:19", "God is not man, that he should lie, or a son of man, that he should change his mind. Has he said, and will he not do it? Or has he spoken, and will he not fulfill it?"),
        ("Isaiah 26:3", "You keep him in perfect peace whose mind is stayed on you, because he trusts in you."),
        ("1 Peter 5:7", "casting all your anxieties on him, because he cares for you."),
        ("Romans 8:32", "He who did not spare his own Son but gave him up for us all, how will he not also with him graciously give us all things?"),
        ("Philippians 4:19", "And my God will supply every need of yours according to his riches in glory in Christ Jesus."),
        ("Hebrews 2:18", "For because he himself has suffered when tempted, he is able to help those who are being tempted."),
        ("Psalm 119:9 - 11", "How can a young man keep his way pure? By guarding it according to your word. With my whole heart I seek you; let me not wander from your commandments! I have stored up your word in my heart, that I might not sin against you."),
        ("Matthew 6:33", "But seek first the kingdom of God and his righteousness, and all these things will be added to you."),
        ("Luke 9:23", "And he said to all, If anyone would come after me, let him deny himself and take up his cross daily and follow me."),
        ("1 John 2:15 - 16", "Do not love the world or the things in the world. If anyone loves the world, the love of the Father is not in him. For all that is in the world - the desires of the flesh and the desires of the eyes and pride of life - is not from the Father but is from the world."),
        ("Romans 12:2", "Do not be conformed to this world, but be transformed by the renewal of your mind, that by testing you may discern what is the will of God, what is good and acceptable and perfect."),
        ("1 Corinthians 15:58", "Therefore, my beloved brothers, be steadfast, immovable, always abounding in the work of the Lord, knowing that in the Lord your labor is not in vain."),
        ("Hebrews 12:3", "Consider him who endured from sinners such hostility against himself, so that you may not grow weary or fainthearted."),
        ("Mark 10:45", "For even the Son of Man came not to be served but to serve, and to give his life as a ransom for many."),
        ("2 Corinthians 4:4 - 6", "In their case the god of this world has blinded the minds of the unbelievers, to keep them from seeing the light of the gospel of the glory of Christ, who is the image of God. For what we proclaim is not ourselves, but Jesus Christ as Lord, with ourselves as your servants for Jesus' sake. For God, who said, Let light shine out of darkness, has shone in our hearts to give the light of the knowledge of the glory of God in the face of Jesus Christ."),
        ("2 Corinthians 9:6", "The point is this: whoever sows sparingly will also reap sparingly, and whoever sows bountifully will also reap bountifully."),
        ("Acts 1:8", "But you will receive power when the Holy Spirit has come upon you, and you will be my witnesses in Jerusalem and in all Judea and Samaria, and to the end of the earth."),
        ("Matthew 28:19 - 20", "Go therefore and make disciples of all nations, baptizing them in the name of the Father and of the Son and of the Holy Spirit, teaching them to observe all that I have commanded you. And behold, I am with you always, to the end of the age."),
        ("John 13:34 - 35", "A new commandment I give to you, that you love one another: just as I have loved you, you also are to love one another. By this all people will know that you are my disciples, if you have love for one another."),
        ("1 John 3:18", "Little children, let us not love in word or talk but in deed and in truth."),
        ("Philippians 2:3 - 4", "Do nothing from selfish ambition or conceit, but in humility count others more significant than yourselves. Let each of you look not only to his own interests, but also to the interests of others."),
        ("1 Peter 5:5 - 6", "Likewise, you who are younger, be subject to the elders. Clothe yourselves, all of you, with humility toward one another, for God opposes the proud but gives grace to the humble. Humble yourselves, therefore, under the mighty hand of God so that at the proper time he may exalt you,"),
        ("Ephesians 5:4 - 5", "Let there be no filthiness nor foolish talk nor crude joking, which are out of place, but instead let there be thanksgiving. For you may be sure of this, that everyone who is sexually immoral or impure, or who is covetous (that is, an idolater), has no inheritance in the kingdom of Christ and God."),
        ("1 Peter 2:11", "Beloved, I urge you as sojourners and exiles to abstain from the passions of the flesh, which wage war against your soul."),
        ("Acts 24:16", "So I always take pains to have a clear conscience toward both God and man."),
        ("Hebrews 11:6", "And without faith it is impossible to please him, for whoever would draw near to God must believe that he exists and that he rewards those who seek him."),
        ("Galatians 6:9 - 10", "And let us not grow weary of doing good, for in due season we will reap, if we do not give up. So then, as we have opportunity, let us do good to everyone, and especially to those who are of the household of faith."),
        ("Matthew 5:16", "In the same way, let your light shine before others, so that they may see your good works and give glory to your Father who is in heaven."),
        ("Leviticus 17:11", "For the life of the flesh is in the blood, and I have given it for you on the altar to make atonement for your souls, for it is the blood that makes atonement by the life."),
        ("Psalm 23:1 - 6", "The LORD is my shepherd; I shall not want. He makes me lie down in green pastures. He leads me beside still waters. He restores my soul. He leads me in paths of righteousness for his name's sake. Even though I walk through the valley of the shadow of death, I will fear no evil, for you are with me; your rod and your staff, they comfort me. You prepare a table before me in the presence of my enemies; you anoint my head with oil; my cup overflows. Surely goodness and mercy shall follow me all the days of my life, and I shall dwell in the house of the LORD forever."),
        ("Psalm 66:18", "If I had cherished iniquity in my heart, the Lord would not have listened."),
        ("Psalm 119:18", "Open my eyes, that I may behold wondrous things out of your law."),
        ("Proverbs 19:21", "Many are the plans in the mind of a man, but it is the purpose of the LORD that will stand."),
        ("Isaiah 9:6", "For to us a child is born, to us a son is given; and the government shall be upon his shoulder, and his name shall be called Wonderful Counselor, Mighty God, Everlasting Father, Prince of Peace."),
        ("Jeremiah 31:31 - 34", "Behold, the days are coming, declares the LORD, when I will make a new covenant with the house of Israel and the house of Judah, not like the covenant that I made with their fathers on the day when I took them by the hand to bring them out of the land of Egypt, my covenant that they broke, though I was their husband, declares the LORD. For this is the covenant that I will make with the house of Israel after those days, declares the LORD: I will put my law within them, and I will write it on their hearts. And I will be their God, and they shall be my people. And no longer shall each one teach his neighbor and each his brother, saying, 'Know the LORD,' for they shall all know me, from the least of them to the greatest, declares the LORD. For I will forgive their iniquity, and I will remember their sin no more."),
        ("Jeremiah 32:40", "I will make with them an everlasting covenant, that I will not turn away from doing good to them. And I will put the fear of me in their hearts, that they may not turn from me."),
        ("Matthew 4:19", "And he said to them, Follow me, and I will make you fishers of men."),
        ("Matthew 25:40", "And the King will answer them, 'Truly, I say to you, as you did it to one of the least of these my brothers, you did it to me.'"),
        ("John 3:16", "For God so loved the world, that he gave his only Son, that whoever believes in him should not perish but have eternal life."),
        ("John 6:37", "All that the Father gives me will come to me, and whoever comes to me I will never cast out."),
        ("John 8:58 - 59", "Jesus said to them, Truly, truly, I say to you, before Abraham was, I am. So they picked up stones to throw at him, but Jesus hid himself and went out of the temple."),
        ("John 10:27 - 29", "My sheep hear my voice, and I know them, and they follow me. I give them eternal life, and they will never perish, and no one will snatch them out of my hand. My Father, who has given them to me, is greater than all, and no one is able to snatch them out of the Father's hand."),
        ("John 16:24", "Until now you have asked nothing in my name. Ask, and you will receive, that your joy may be full."),
        ("Acts 17:24 - 26", "The God who made the world and everything in it, being Lord of heaven and earth, does not live in temples made by man, nor is he served by human hands, as though he needed anything, since he himself gives to all mankind life and breath and everything. And he made from one man every nation of mankind to live on all the face of the earth, having determined allotted periods and the boundaries of their dwelling place,"),
        ("Romans 1:5", "through whom we have received grace and apostleship to bring about the obedience of faith for the sake of his name among all the nations,"),
        ("Romans 1:18", "For the wrath of God is revealed from heaven against all ungodliness and unrighteousness of men, who by their unrighteousness suppress the truth."),
        ("Romans 3:28", "For we hold that one is justified by faith apart from works of the law."),
        ("Romans 6:21", "But what fruit were you getting at that time from the things of which you are now ashamed? For the end of those things is death."),
        ("Romans 8:28 - 29", "And we know that for those who love God all things work together for good, for those who are called according to his purpose. For those whom he foreknew he also predestined to be conformed to the image of his Son, in order that he might be the firstborn among many brothers."),
        ("Romans 8:30", "And those whom he predestined he also called, and those whom he called he also justified, and those whom he justified he also glorified."),
        ("Romans 10:9", "because, if you confess with your mouth that Jesus is Lord and believe in your heart that God raised him from the dead, you will be saved."),
        ("1 Corinthians 6:19 - 20", "Or do you not know that your body is a temple of the Holy Spirit within you, whom you have from God? You are not your own, for you were bought with a price. So glorify God in your body."),
        ("1 Corinthians 10:13", "No temptation has overtaken you that is not common to man. God is faithful, and he will not let you be tempted beyond your ability, but with the temptation he will also provide the way of escape, that you may be able to endure it."),
        ("1 Corinthians 11:26", "For as often as you eat this bread and drink the cup, you proclaim the Lord's death until he comes."),
        ("2 Corinthians 12:9", "But he said to me, My grace is sufficient for you, for my power is made perfect in weakness. Therefore I will boast all the more gladly of my weaknesses, so that the power of Christ may rest upon me."),
        ("Galatians 3:16 - 26", "Now the promises were made to Abraham and to his offspring. It does not say, And to offsprings, referring to many, but referring to one, And to your offspring, who is Christ. This is what I mean: the law, which came 430 years afterward, does not annul a covenant previously ratified by God, so as to make the promise void. For if the inheritance comes by the law, it no longer comes by promise; but God gave it to Abraham by a promise. Why then the law? It was added because of transgressions, until the offspring should come to whom the promise had been made, and it was put in place through angels by an intermediary. Now an intermediary implies more than one, but God is one. Is the law then contrary to the promises of God? Certainly not! For if a law had been given that could give life, then righteousness would indeed be by the law. But the Scripture imprisoned everything under sin, so that the promise by faith in Jesus Christ might be given to those who believe. Now before faith came, we were held captive under the law, imprisoned until the coming faith would be revealed. So then, the law was our guardian until Christ came, in order that we might be justified by faith. But now that faith has come, we are no longer under a guardian, for in Christ Jesus you are all sons of God, through faith."),
        ("Galatians 5:16", "But I say, walk by the Spirit, and you will not gratify the desires of the flesh."),
        ("Ephesians 2:1 - 10", "And you were dead in the trespasses and sins in which you once walked, following the course of this world, following the prince of the power of the air, the spirit that is now at work in the sons of disobedience - among whom we all once lived in the passions of our flesh, carrying out the desires of the body and the mind, and were by nature children of wrath, like the rest of mankind. But God, being rich in mercy, because of the great love with which he loved us, even when we were dead in our trespasses, made us alive together with Christ - by grace you have been saved - and raised us up with him and seated us with him in the heavenly places in Christ Jesus, so that in the coming ages he might show the immeasurable riches of his grace in kindness toward us in Christ Jesus. For by grace you have been saved through faith. And this is not your own doing; it is the gift of God, not a result of works, so that no one may boast. For we are his workmanship, created in Christ Jesus for good works, which God prepared beforehand, that we should walk in them."),
        ("Ephesians 5:15 - 17", "Look carefully then how you walk, not as unwise but as wise, making the best use of the time, because the days are evil. Therefore do not be foolish, but understand what the will of the Lord is."),
        ("Ephesians 6:10 - 18", "Finally, be strong in the Lord and in the strength of his might. Put on the whole armor of God, that you may be able to stand against the schemes of the devil. For we do not wrestle against flesh and blood, but against the rulers, against the authorities, against the cosmic powers over this present darkness, against the spiritual forces of evil in the heavenly places. Therefore take up the whole armor of God, that you may be able to withstand in the evil day, and having done all, to stand firm. Stand therefore, having fastened on the belt of truth, and having put on the breastplate of righteousness, and, as shoes for your feet, having put on the readiness given by the gospel of peace. In all circumstances take up the shield of faith, with which you can extinguish all the flaming darts of the evil one; and take the helmet of salvation, and the sword of the Spirit, which is the word of God, praying at all times in the Spirit, with all prayer and supplication. To that end, keep alert with all perseverance, making supplication for all the saints,"),
        ("Philippians 4:4 - 8", "Rejoice in the Lord always; again I will say, rejoice. Let your reasonableness be known to everyone. The Lord is at hand; do not be anxious about anything, but in everything by prayer and supplication with thanksgiving let your requests be made known to God. And the peace of God, which surpasses all understanding, will guard your hearts and your minds in Christ Jesus. Finally, brothers, whatever is true, whatever is honorable, whatever is just, whatever is pure, whatever is lovely, whatever is commendable, if there is any excellence, if there is anything worthy of praise, think about these things."),
        ("1 Timothy 6:3 - 10", "If anyone teaches a different doctrine and does not agree with the sound words of our Lord Jesus Christ and the teaching that accords with godliness, he is puffed up with conceit and understands nothing. He has an unhealthy craving for controversy and for quarrels about words, which produce envy, dissension, slander, evil suspicions, and constant friction among people who are depraved in mind and deprived of the truth, imagining that godliness is a means of gain. But godliness with contentment is great gain, for we brought nothing into the world, and we cannot take anything out of the world. But if we have food and clothing, with these we will be content. But those who desire to be rich fall into temptation, into a snare, into many senseless and harmful desires that plunge people into ruin and destruction. For the love of money is a root of all kinds of evils. It is through this craving that some have wandered away from the faith and pierced themselves with many pangs."),
        ("2 Timothy 2:23 - 26", "Have nothing to do with foolish, ignorant controversies; you know that they breed quarrels. And the Lord's servant must not be quarrelsome but kind to everyone, able to teach, patiently enduring evil, correcting his opponents with gentleness. God may perhaps grant them repentance leading to a knowledge of the truth, and they may come to their senses and escape from the snare of the devil, after being captured by him to do his will."),
        ("Titus 2:11 - 14", "For the grace of God has appeared, bringing salvation for all people, training us to renounce ungodliness and worldly passions, and to live self - controlled, upright, and godly lives in the present age, waiting for our blessed hope, the appearing of the glory of our great God and Savior Jesus Christ, who gave himself for us to redeem us from all lawlessness and to purify for himself a people for his own possession who are zealous for good works."),
        ("Hebrews 5:9", "And being made perfect, he became the source of eternal salvation to all who obey him,"),
        ("Hebrews 10:1 - 4", "For since the law has but a shadow of the good things to come instead of the true form of these realities, it can never, by the same sacrifices that are continually offered every year, make perfect those who draw near. Otherwise, would they not have ceased to be offered, since the worshipers, having once been cleansed, would no longer have any consciousness of sins? But in these sacrifices there is a reminder of sins every year. For it is impossible for the blood of bulls and goats to take away sins."),
        ("Hebrews 12:11", "For the moment all discipline seems painful rather than pleasant, but later it yields the peaceful fruit of righteousness to those who have been trained by it."),
        ("James 1:19 - 21", "Know this, my beloved brothers: let every person be quick to hear, slow to speak, slow to anger; for the anger of man does not produce the righteousness of God. Therefore put away all filthiness and rampant wickedness and receive with meekness the implanted word, which is able to save your souls."),
        ("1 Peter 2:2 - 3", "Like newborn infants, long for the pure spiritual milk, that by it you may grow up into salvation - if indeed you have tasted that the Lord is good."),
        ("1 Peter 3:15 - 17", "but in your hearts honor Christ the Lord as holy, always being prepared to make a defense to anyone who asks you for a reason for the hope that is in you; yet do it with gentleness and respect, having a good conscience, so that, when you are slandered, those who revile your good behavior in Christ may be put to shame. For it is better to suffer for doing good, if that should be God's will, than for doing evil."),
        ("2 Peter 1:3", "His divine power has granted to us all things that pertain to life and godliness, through the knowledge of him who called us to his own glory and excellence,"),
        ("1 John 2:1", "My little children, I am writing these things to you so that you may not sin. But if anyone does sin, we have an advocate with the Father, Jesus Christ the righteous."),
        ("Acts 4:12", "And there is salvation in no one else, for there is no other name under heaven given among men by which we must be saved."),
    ],
    "health": [
        ("1 Thessalonians 5:18", "give thanks in all circumstances; for this is the will of God in Christ Jesus for you."),
        ("James 1:19", "Know this, my beloved brothers: let every person be quick to hear, slow to speak, slow to anger;"),
        ("Ezekiel 36:26", "And I will give you a new heart, and a new spirit I will put within you. And I will remove the heart of stone from your flesh and give you a heart of flesh."),
        ("Ephesians 6:12", "For we do not wrestle against flesh and blood, but against the rulers, against the authorities, against the cosmic powers over this present darkness, against the spiritual forces of evil in the heavenly places."),
        ("Romans 6:5", "For if we have been united with him in a death like his, we shall certainly be united with him in a resurrection like his."),
        ("Hebrews 4:16", "Let us then with confidence draw near to the throne of grace, that we may receive mercy and find grace to help in time of need."),
        ("Philippians 2:12-13", "Therefore, my beloved, as you have always obeyed, so now, not only as in my presence but much more in my absence, work out your own salvation with fear and trembling, for it is God who works in you, both to will and to work for his good pleasure."),
        ("Mark 11:24", "Therefore I tell you, whatever you ask in prayer, believe that you have received it, and it will be yours."),
        ("Esther 4:14", "For if you keep silent at this time, relief and deliverance will rise for the Jews from another place, but you and your father's house will perish. And who knows whether you have not come to the kingdom for such a time as this?"),
        ("Romans 10:17", "So faith comes from hearing, and hearing through the word of Christ."),
        ("1 Peter 3:15", "but in your hearts honor Christ the Lord as holy, always being prepared to make a defense to anyone who asks you for a reason for the hope that is in you; yet do it with gentleness and respect,"),
        ("Matthew 20:28", "even as the Son of Man came not to be served but to serve, and to give his life as a ransom for many."),
        ("Psalms 143:8", "Let me hear in the morning of your steadfast love, for in you I trust. Make me know the way I should go, for to you I lift up my soul."),
        ("Ephesians 2:10", "For we are his workmanship, created in Christ Jesus for good works, which God prepared beforehand, that we should walk in them."),
        ("Joshua 1:9", "Have I not commanded you? Be strong and courageous. Do not be frightened, and do not be dismayed, for the Lord your God is with you wherever you go."),
        ("Romans 5:1", "Therefore, since we have been justified by faith, we have peace with God through our Lord Jesus Christ."),
        ("Psalms 139:23-24", "Search me, O God, and know my heart! Try me and know my thoughts! And see if there be any grievous way in me, and lead me in the way everlasting!"),
        ("Romans 8:31", "What then shall we say to these things? If God is for us, who can be against us?"),
        ("1 John 3:1", "See what kind of love the Father has given to us, that we should be called children of God; and so we are. The reason why the world does not know us is that it did not know him."),
        ("Ephesians 5:1-2", "Therefore be imitators of God, as beloved children. And walk in love, as Christ loved us and gave himself up for us, a fragrant offering and sacrifice to God."),
        ("Matthew 5:43-44", "You have heard that it was said, You shall love your neighbor and hate your enemy. But I say to you, Love your enemies and pray for those who persecute you,"),
        ("Romans 12:10", "Love one another with brotherly affection. Outdo one another in showing honor."),
        ("Colossians 3:13", "bearing with one another and, if one has a complaint against another, forgiving each other; as the Lord has forgiven you, so you also must forgive."),
        ("Matthew 7:1-2", "Judge not, that you be not judged. For with the judgment you pronounce you will be judged, and with the measure you use it will be measured to you."),
        ("Romans 8:26", "Likewise the Spirit helps us in our weakness. For we do not know what to pray for as we ought, but the Spirit himself intercedes for us with groanings too deep for words."),
        ("Philippians 4:6-7", "do not be anxious about anything, but in everything by prayer and supplication with thanksgiving let your requests be made known to God. And the peace of God, which surpasses all understanding, will guard your hearts and your minds in Christ Jesus."),
        ("1 John 5:14", "And this is the confidence that we have toward him, that if we ask anything according to his will he hears us."),
        ("Matthew 9:37-38", "Then he said to his disciples, The harvest is plentiful, but the laborers are few; therefore pray earnestly to the Lord of the harvest to send out laborers into his harvest."),
        ("1 Corinthians 3:7", "So neither he who plants nor he who waters is anything, but only God who gives the growth."),
        ("Deuteronomy 7:9", "Know therefore that the Lord your God is God, the faithful God who keeps covenant and steadfast love with those who love him and keep his commandments, to a thousand generations,"),
        ("Jeremiah 29:13", "You will seek me and find me, when you seek me with all your heart."),
        ("Psalms 27:4", "One thing have I asked of the Lord, that will I seek after: that I may dwell in the house of the Lord all the days of my life, to gaze upon the beauty of the Lord and to inquire in his temple."),
        ("2 Corinthians 4:16", "So we do not lose heart. Though our outer self is wasting away, our inner self is being renewed day by day."),
        ("Jeremiah 31:31-34", "Behold, the days are coming, declares the Lord, when I will make a new covenant with the house of Israel and the house of Judah, not like the covenant that I made with their fathers on the day when I took them by the hand to bring them out of the land of Egypt, my covenant that they broke, though I was their husband, declares the Lord. For this is the covenant that I will make with the house of Israel after those days, declares the Lord: I will put my law within them, and I will write it on their hearts. And I will be their God, and they shall be my people. And no longer shall each one teach his neighbor and each his brother, saying, Know the Lord, for they shall all know me, from the least of them to the greatest, declares the Lord. For I will forgive their iniquity, and I will remember their sin no more."),
        ("Isaiah 43:18-19", "Remember not the former things, nor consider the things of old. Behold, I am doing a new thing; now it springs forth, do you not perceive it? I will make a way in the wilderness and rivers in the desert."),
        ("Hebrews 10:24-25", "And let us consider how to stir up one another to love and good works, not neglecting to meet together, as is the habit of some, but encouraging one another, and all the more as you see the Day drawing near."),
        ("Psalms 143:10", "Teach me to do your will, for you are my God! Let your good Spirit lead me on level ground!"),
        ("James 1:22-24", "But be doers of the word, and not hearers only, deceiving yourselves. For if anyone is a hearer of the word and not a doer, he is like a man who looks intently at his natural face in a mirror. For he looks at himself and goes away and at once forgets what he was like."),
        ("Psalms 73:26", "My flesh and my heart may fail, but God is the strength of my heart and my portion forever."),
        ("Matthew 1:21", "She will bear a son, and you shall call his name Jesus, for he will save his people from their sins."),
        ("Colossians 3:17", "And whatever you do, in word or deed, do everything in the name of the Lord Jesus, giving thanks to God the Father through him."),
        ("1 John 4:15", "Whoever confesses that Jesus is the Son of God, God abides in him, and he in God."),
        ("Psalms 147:11", "but the Lord takes pleasure in those who fear him, in those who hope in his steadfast love."),
        ("Isaiah 40:31", "but they who wait for the Lord shall renew their strength; they shall mount up with wings like eagles; they shall run and not be weary; they shall walk and not faint."),
        ("1 John 4:18", "There is no fear in love, but perfect love casts out fear. For fear has to do with punishment, and whoever fears has not been perfected in love."),
        ("Psalms 107:1", "Oh give thanks to the Lord, for he is good, for his steadfast love endures forever!"),
        ("1 Thessalonians 5:16-18", "Rejoice always, pray without ceasing, give thanks in all circumstances; for this is the will of God in Christ Jesus for you."),
        ("Psalms 23:6", "Surely goodness and mercy shall follow me all the days of my life, and I shall dwell in the house of the Lord forever."),
        ("Proverbs 10:17", "Whoever heeds instruction is on the path to life, but he who rejects reproof leads others astray."),
        ("Psalms 25:5", "Lead me in your truth and teach me, for you are the God of my salvation; for you I wait all the day long."),
        ("Psalms 55:22", "Cast your burden on the Lord, and he will sustain you; he will never permit the righteous to be moved."),
        ("Romans 10:10", "For with the heart one believes and is justified, and with the mouth one confesses and is saved."),
        ("2 Thessalonians 3:3", "But the Lord is faithful. He will establish you and guard you against the evil one."),
        ("Matthew 7:7", "Ask, and it will be given to you; seek, and you will find; knock, and it will be opened to you."),
        ("2 Corinthians 9:8", "And God is able to make all grace abound to you, so that having all sufficiency in all things at all times, you may abound in every good work."),
        ("Matthew 7:13-14", "Enter by the narrow gate. For the gate is wide and the way is easy that leads to destruction, and those who enter by it are many. For the gate is narrow and the way is hard that leads to life, and those who find it are few."),
        ("Isaiah 55:11", "so shall my word be that goes out from my mouth; it shall not return to me empty, but it shall accomplish that which I purpose, and shall succeed in the thing for which I sent it."),
        ("Mark 8:35", "For whoever would save his life will lose it, but whoever loses his life for my sake and the gospel's will save it."),
        ("1 Peter 4:8", "Above all, keep loving one another earnestly, since love covers a multitude of sins."),
        ("Mark 16:15", "And he said to them, Go into all the world and proclaim the gospel to the whole creation."),
        ("Psalms 32:8", "I will instruct you and teach you in the way you should go; I will counsel you with my eye upon you."),
        ("Matthew 22:37-39", "And he said to him, You shall love the Lord your God with all your heart and with all your soul and with all your mind. This is the great and first commandment. And a second is like it: You shall love your neighbor as yourself."),
        ("Psalms 34:4-5", "I sought the Lord, and he answered me and delivered me from all my fears. Those who look to him are radiant, and their faces shall never be ashamed."),
        ("Isaiah 41:13", "For I, the Lord your God, hold your right hand; it is I who say to you, Fear not, I am the one who helps you."),
        ("Philippians 4:6", "do not be anxious about anything, but in everything by prayer and supplication with thanksgiving let your requests be made known to God."),
        ("2 Corinthians 4:18", "as we look not to the things that are seen but to the things that are unseen. For the things that are seen are transient, but the things that are unseen are eternal."),
        ("1 John 1:7", "But if we walk in the light, as he is in the light, we have fellowship with one another, and the blood of Jesus his Son cleanses us from all sin."),
        ("Psalms 34:18", "The Lord is near to the brokenhearted and saves the crushed in spirit."),
        ("James 1:12", "Blessed is the man who remains steadfast under trial, for when he has stood the test he will receive the crown of life, which God has promised to those who love him."),
        ("Philippians 2:13", "for it is God who works in you, both to will and to work for his good pleasure."),
        ("Psalm 49:12-20", "Man in his pomp will not remain; he is like the beasts that perish. This is the path of those who have foolish confidence; yet after them people approve of their boasts. Like sheep they are appointed for Sheol; death shall be their shepherd, and the upright shall rule over them in the morning. Their form shall be consumed in Sheol, with no place to dwell. But God will ransom my soul from the power of Sheol, for he will receive me. Be not afraid when a man becomes rich, when the glory of his house increases. For when he dies he will carry nothing away; his glory will not go down after him. For though, while he lives, he counts himself blessed—and though you get praise when you do well for yourself—his soul will go to the generation of his fathers, who will never again see light. Man in his pomp yet without understanding is like the beasts that perish."),
        ("Matthew 11:28", "Come to me, all who labor and are heavy laden, and I will give you rest."),
        ("Philippians 4:8", "Finally, brothers, whatever is true, whatever is honorable, whatever is just, whatever is pure, whatever is lovely, whatever is commendable, if there is any excellence, if there is anything worthy of praise, think about these things."),
        ("Philippians 2:3", "Do nothing from selfish ambition or conceit, but in humility count others more significant than yourselves."),
        ("Psalms 59:16", "But I will sing of your strength; I will sing aloud of your steadfast love in the morning. For you have been to me a fortress and a refuge in the day of my distress."),
        ("Ephesians 3:20-21", "Now to him who is able to do far more abundantly than all that we ask or think, according to the power at work within us, to him be glory in the church and in Christ Jesus throughout all generations, forever and ever. Amen."),
        ("2 Timothy 3:16-17", "All Scripture is breathed out by God and profitable for teaching, for reproof, for correction, and for training in righteousness, that the man of God may be complete, equipped for every good work."),
        ("Romans 8:18", "For I consider that the sufferings of this present time are not worth comparing with the glory that is to be revealed to us."),
        ("Matthew 7:8", "For everyone who asks receives, and the one who seeks finds, and to the one who knocks it will be opened."),
        ("Galatians 5:13", "For you were called to freedom, brothers. Only do not use your freedom as an opportunity for the flesh, but through love serve one another."),
        ("Matthew 6:21", "For where your treasure is, there your heart will be also."),
        ("James 1:27", "Religion that is pure and undefiled before God the Father is this: to visit orphans and widows in their affliction, and to keep oneself unstained from the world."),
        ("1 Timothy 4:12", "Let no one despise you for your youth, but set the believers an example in speech, in conduct, in love, in faith, in purity."),
        ("Matthew 6:19", "Do not lay up for yourselves treasures on earth, where moth and rust destroy and where thieves break in and steal,"),
        ("1 Corinthians 13:4-7", "Love is patient and kind; love does not envy or boast; it is not arrogant or rude. It does not insist on its own way; it is not irritable or resentful; it does not rejoice at wrongdoing, but rejoices with the truth. Love bears all things, believes all things, hopes all things, endures all things."),
        ("Galatians 6:9", "And let us not grow weary of doing good, for in due season we will reap, if we do not give up."),
        ("Galatians 5:22-23", "But the fruit of the Spirit is love, joy, peace, patience, kindness, goodness, faithfulness, gentleness, self-control; against such things there is no law."),
        ("Ephesians 6:18", "praying at all times in the Spirit, with all prayer and supplication. To that end, keep alert with all perseverance, making supplication for all the saints,"),
        ("James 1:5", "If any of you lacks wisdom, let him ask God, who gives generously to all without reproach, and it will be given him."),
        ("1 John 4:13-18", "By this we know that we abide in him and he in us, because he has given us of his Spirit. And we have seen and testify that the Father has sent his Son to be the Savior of the world. Whoever confesses that Jesus is the Son of God, God abides in him, and he in God. So we have come to know and to believe the love that God has for us. God is love, and whoever abides in love abides in God, and God abides in him. By this is love perfected with us, so that we may have confidence for the day of judgment, because as he is so also are we in this world. There is no fear in love, but perfect love casts out fear. For fear has to do with punishment, and whoever fears has not been perfected in love."),
        ("Titus 2:11-12", "For the grace of God has appeared, bringing salvation for all people, training us to renounce ungodliness and worldly passions, and to live self-controlled, upright, and godly lives in the present age,"),
        ("Luke 12:8-12", "And I tell you, everyone who acknowledges me before men, the Son of Man also will acknowledge before the angels of God, but the one who denies me before men will be denied before the angels of God. And everyone who speaks a word against the Son of Man will be forgiven, but the one who blasphemes against the Holy Spirit will not be forgiven. And when they bring you before the synagogues and the rulers and the authorities, do not be anxious about how you should defend yourself or what you should say, for the Holy Spirit will teach you in that very hour what you ought to say."),
        ("John 11:25-26", "Jesus said to her, I am the resurrection and the life. Whoever believes in me, though he die, yet shall he live, and everyone who lives and believes in me shall never die. Do you believe this?"),
        ("John 15:4-5", "Abide in me, and I in you. As the branch cannot bear fruit by itself, unless it abides in the vine, neither can you, unless you abide in me. I am the vine; you are the branches. Whoever abides in me and I in him, he it is that bears much fruit, for apart from me you can do nothing."),
        ("1 Corinthians 10:12-13", "Therefore let anyone who thinks that he stands take heed lest he fall. No temptation has overtaken you that is not common to man. God is faithful, and he will not let you be tempted beyond your ability, but with the temptation he will also provide the way of escape, that you may be able to endure it."),
        ("James 4:17", "So whoever knows the right thing to do and fails to do it, for him it is sin."),
        ("Psalms 23:4", "Even though I walk through the valley of the shadow of death, I will fear no evil, for you are with me; your rod and your staff, they comfort me."),
        ("1 John 4:4", "Little children, you are from God and have overcome them, for he who is in you is greater than he who is in the world."),
        ("Psalms 139:13-14", "For you formed my inward parts; you knitted me together in my mother's womb. I praise you, for I am fearfully and wonderfully made. Wonderful are your works; my soul knows it very well."),
        ("Psalms 51:11-12", "Cast me not away from your presence, and take not your Holy Spirit from me. Restore to me the joy of your salvation, and uphold me with a willing spirit."),
        ("Proverbs 16:3", "Commit your work to the Lord, and your plans will be established."),
    ],
    "healing": [
        ("Galatians 1:10", "For am I now seeking the approval of man, or of God? Or am I trying to please man? If I were still trying to please man, I would not be a servant of Christ."),
        ("Ephesians 4:29", "Let no corrupting talk come out of your mouths, but only such as is good for building up, as fits the occasion, that it may give grace to those who hear."),
        ("Hebrews 4:12", "For the word of God is living and active, sharper than any two-edged sword, piercing to the division of soul and of spirit, of joints and of marrow, and discerning the thoughts and intentions of the heart."),
        ("Romans 5:3-5", "Not only that, but we rejoice in our sufferings, knowing that suffering produces endurance, and endurance produces character, and character produces hope, and hope does not put us to shame, because God's love has been poured into our hearts through the Holy Spirit who has been given to us."),
        ("2 Timothy 1:7", "for God gave us a spirit not of fear but of power and love and self-control."),
        ("Proverbs 29:25", "The fear of man lays a snare, but whoever trusts in the Lord is safe."),
        ("James 1:2-3", "Count it all joy, my brothers, when you meet trials of various kinds, for you know that the testing of your faith produces steadfastness."),
        ("Matthew 19:26", "But Jesus looked at them and said, With man this is impossible, but with God all things are possible."),
        ("Psalms 19:14", "Let the words of my mouth and the meditation of my heart be acceptable in your sight, O Lord, my rock and my redeemer."),
        ("Proverbs 16:9", "The heart of man plans his way, but the Lord establishes his steps."),
        ("Acts 3:19", "Repent therefore, and turn back, that your sins may be blotted out,"),
        ("Matthew 6:34", "Therefore do not be anxious about tomorrow, for tomorrow will be anxious for itself. Sufficient for the day is its own trouble."),
        ("Proverbs 3:5-6", "Trust in the Lord with all your heart, and do not lean on your own understanding. In all your ways acknowledge him, and he will make straight your paths."),
        ("Psalms 42:11", "Why are you cast down, O my soul, and why are you in turmoil within me? Hope in God; for I shall again praise him, my salvation and my God."),
        ("Romans 8:31-32", "What then shall we say to these things? If God is for us, who can be against us? He who did not spare his own Son but gave him up for us all, how will he not also with him graciously give us all things?"),
        ("Deuteronomy 31:6", "Be strong and courageous. Do not fear or be in dread of them, for it is the Lord your God who goes with you. He will not leave you or forsake you."),
        ("Isaiah 53:5", "But he was pierced for our transgressions; he was crushed for our iniquities; upon him was the chastisement that brought us peace, and with his wounds we are healed."),
        ("Psalms 73:25-26", "Whom have I in heaven but you? And there is nothing on earth that I desire besides you. My flesh and my heart may fail, but God is the strength of my heart and my portion forever."),
        ("Mark 8:35-36", "For whoever would save his life will lose it, but whoever loses his life for my sake and the gospel's will save it. For what does it profit a man to gain the whole world and forfeit his soul?"),
        ("1 Peter 1:13", "Therefore, preparing your minds for action, and being sober-minded, set your hope fully on the grace that will be brought to you at the revelation of Jesus Christ."),
        ("1 Thessalonians 5:9-10", "For God has not destined us for wrath, but to obtain salvation through our Lord Jesus Christ, who died for us so that whether we are awake or asleep we might live with him."),
        ("Hebrews 4:15-16", "For we do not have a high priest who is unable to sympathize with our weaknesses, but one who in every respect has been tempted as we are, yet without sin. Let us then with confidence draw near to the throne of grace, that we may receive mercy and find grace to help in time of need."),
        ("John 1:1-2", "In the beginning was the Word, and the Word was with God, and the Word was God. He was in the beginning with God."),
        ("2 Corinthians 7:10", "For godly grief produces a repentance that leads to salvation without regret, whereas worldly grief produces death."),
        ("James 3:13", "Who is wise and understanding among you? By his good conduct let him show his works in the meekness of wisdom."),
        ("Colossians 3:2", "Set your minds on things that are above, not on things that are on earth."),
        ("Romans 10:14", "How then will they call on him in whom they have not believed? And how are they to believe in him of whom they have never heard? And how are they to hear without someone preaching?"),
        ("Acts 20:35", "In all things I have shown you that by working hard in this way we must help the weak and remember the words of the Lord Jesus, how he himself said, It is more blessed to give than to receive."),
        ("John 15:2", "Every branch in me that does not bear fruit he takes away, and every branch that does bear fruit he prunes, that it may bear more fruit."),
        ("Romans 8:6", "For to set the mind on the flesh is death, but to set the mind on the Spirit is life and peace."),
        ("Galatians 6:2", "Bear one another's burdens, and so fulfill the law of Christ."),
        ("2 John 1:6", "And this is love, that we walk according to his commandments; this is the commandment, just as you have heard from the beginning, so that you should walk in it."),
        ("Hebrews 4:10-11", "for whoever has entered God's rest has also rested from his works as God did from his. Let us therefore strive to enter that rest, so that no one may fall by the same sort of disobedience."),
        ("Luke 9:23-24", "And he said to all, If anyone would come after me, let him deny himself and take up his cross daily and follow me. For whoever would save his life will lose it, but whoever loses his life for my sake will save it."),
        ("1 Corinthians 13:4", "Love is patient and kind; love does not envy or boast; it is not arrogant"),
        ("Luke 6:38", "give, and it will be given to you. Good measure, pressed down, shaken together, running over, will be put into your lap. For with the measure you use it will be measured back to you."),
        ("1 John 4:19", "We love because he first loved us."),
        ("Acts 20:24", "But I do not account my life of any value nor as precious to myself, if only I may finish my course and the ministry that I received from the Lord Jesus, to testify to the gospel of the grace of God."),
        ("1 Peter 5:6", "Humble yourselves, therefore, under the mighty hand of God so that at the proper time he may exalt you,"),
        ("Joel 2:12-13", "Yet even now, declares the Lord, return to me with all your heart, with fasting, with weeping, and with mourning; and rend your hearts and not your garments. Return to the Lord your God, for he is gracious and merciful, slow to anger, and abounding in steadfast love; and he relents over disaster."),
        ("Colossians 3:23-24", "Whatever you do, work heartily, as for the Lord and not for men, knowing that from the Lord you will receive the inheritance as your reward. You are serving the Lord Christ."),
        ("1 Corinthians 9:24-25", "Do you not know that in a race all the runners run, but only one receives the prize? So run that you may obtain it. Every athlete exercises self-control in all things. They do it to receive a perishable wreath, but we an imperishable."),
        ("John 3:17", "For God did not send his Son into the world to condemn the world, but in order that the world might be saved through him."),
        ("Psalms 51:10", "Create in me a clean heart, O God, and renew a right spirit within me."),
        ("Philippians 1:9-10", "And it is my prayer that your love may abound more and more, with knowledge and all discernment, so that you may approve what is excellent, and so be pure and blameless for the day of Christ,"),
        ("Matthew 4:4", "But he answered, It is written, Man shall not live by bread alone, but by every word that comes from the mouth of God."),
        ("1 Corinthians 1:10", "I appeal to you, brothers, by the name of our Lord Jesus Christ, that all of you agree, and that there be no divisions among you, but that you be united in the same mind and the same judgment."),
        ("2 Corinthians 12:10", "For the sake of Christ, then, I am content with weaknesses, insults, hardships, persecutions, and calamities. For when I am weak, then I am strong."),
        ("John 14:27", "Peace I leave with you; my peace I give to you. Not as the world gives do I give to you. Let not your hearts be troubled, neither let them be afraid."),
        ("Psalms 8:3-4", "When I look at your heavens, the work of your fingers, the moon and the stars, which you have set in place, what is man that you are mindful of him, and the son of man that you care for him?"),
        ("Philippians 1:6", "And I am sure of this, that he who began a good work in you will bring it to completion at the day of Jesus Christ."),
        ("Isaiah 6:8", "And I heard the voice of the Lord saying, Whom shall I send, and who will go for us? Then I said, Here I am! Send me."),
        ("Romans 1:17", "For in it the righteousness of God is revealed from faith for faith, as it is written, The righteous shall live by faith."),
        ("1 Corinthians 15:3-4", "For I delivered to you as of first importance what I also received: that Christ died for our sins in accordance with the Scriptures, that he was buried, that he was raised on the third day in accordance with the Scriptures,"),
        ("Matthew 16:24", "Then Jesus told his disciples, If anyone would come after me, let him deny himself and take up his cross and follow me."),
        ("2 Corinthians 10:5", "We destroy arguments and every lofty opinion raised against the knowledge of God, and take every thought captive to obey Christ,"),
        ("Ephesians 2:4-5", "But God, being rich in mercy, because of the great love with which he loved us, even when we were dead in our trespasses, made us alive together with Christ—by grace you have been saved—"),
        ("Ephesians 2:8-9", "For by grace you have been saved through faith. And this is not your own doing; it is the gift of God, not a result of works, so that no one may boast."),
        ("Galatians 2:16", "yet we know that a person is not justified by works of the law but through faith in Jesus Christ, so we also have believed in Christ Jesus, in order to be justified by faith in Christ and not by works of the law, because by works of the law no one will be justified."),
        ("Romans 5:6-11", "For while we were still weak, at the right time Christ died for the ungodly. For one will scarcely die for a righteous person—though perhaps for a good person one would dare even to die— but God shows his love for us in that while we were still sinners, Christ died for us. Since, therefore, we have now been justified by his blood, much more shall we be saved by him from the wrath of God. For if while we were enemies we were reconciled to God by the death of his Son, much more, now that we are reconciled, shall we be saved by his life. More than that, we also rejoice in God through our Lord Jesus Christ, through whom we have now received reconciliation."),
        ("Luke 13:24", "Strive to enter through the narrow door. For many, I tell you, will seek to enter and will not be able."),
        ("James 2:17-19", "So also faith by itself, if it does not have works, is dead. But someone will say, You have faith and I have works. Show me your faith apart from your works, and I will show you my faith by my works. You believe that God is one; you do well. Even the demons believe—and shudder!"),
        ("Matthew 7:21-23", "Not everyone who says to me, Lord, Lord, will enter the kingdom of heaven, but the one who does the will of my Father who is in heaven. On that day many will say to me, Lord, Lord, did we not prophesy in your name, and cast out demons in your name, and do many mighty works in your name? And then will I declare to them, I never knew you; depart from me, you workers of lawlessness."),
        ("Matthew 5:21-22", "You have heard that it was said to those of old, You shall not murder; and whoever murders will be liable to judgment. But I say to you that everyone who is angry with his brother will be liable to judgment; whoever insults his brother will be liable to the council; and whoever says, You fool! will be liable to the hell of fire."),
        ("1 John 4:20", "If anyone says, I love God, and hates his brother, he is a liar; for he who does not love his brother whom he has seen cannot love God whom he has not seen."),
        ("1 Corinthians 6:9-10", "Or do you not know that the unrighteous will not inherit the kingdom of God? Do not be deceived: neither the sexually immoral, nor idolaters, nor adulterers, nor men who practice homosexuality, nor thieves, nor the greedy, nor drunkards, nor revilers, nor swindlers will inherit the kingdom of God."),
        ("Revelation 21:8", "But as for the cowardly, the faithless, the detestable, as for murderers, the sexually immoral, sorcerers, idolaters, and all liars, their portion will be in the lake that burns with fire and sulfur, which is the second death."),
        ("Galatians 3:10", "For all who rely on works of the law are under a curse; for it is written, Cursed be everyone who does not abide by all things written in the Book of the Law, and do them."),
        ("James 2:10", "For whoever keeps the whole law but fails in one point has become guilty of all of it."),
        ("Galatians 3:13", "Christ redeemed us from the curse of the law by becoming a curse for us—for it is written, Cursed is everyone who is hanged on a tree—"),
        ("2 Corinthians 5:21", "For our sake he made him to be sin who knew no sin, so that in him we might become the righteousness of God."),
        ("1 Peter 2:24", "He himself bore our sins in his body on the tree, that we might die to sin and live to righteousness. By his wounds you have been healed."),
        ("1 Corinthians 15:3-6", "For I delivered to you as of first importance what I also received: that Christ died for our sins in accordance with the Scriptures, that he was buried, that he was raised on the third day in accordance with the Scriptures, and that he appeared to Cephas, then to the twelve. Then he appeared to more than five hundred brothers at one time, most of whom are still alive, though some have fallen asleep."),
        ("1 John 1:9", "If we confess our sins, he is faithful and just to forgive us our sins and to cleanse us from all unrighteousness."),
        ("John 14:6", "Jesus said to him, I am the way, and the truth, and the life. No one comes to the Father except through me."),
        ("1 John 2:23", "No one who denies the Son has the Father. Whoever confesses the Son has the Father also."),
        ("Matthew 10:33", "but whoever denies me before men, I also will deny before my Father who is in heaven."),
        ("1 John 2:22", "Who is the liar but he who denies that Jesus is the Christ? This is the antichrist, he who denies the Father and the Son."),
        ("John 3:36", "Whoever believes in the Son has eternal life; whoever does not obey the Son shall not see life, but the wrath of God remains on him."),
        ("Romans 8:13", "For if you live according to the flesh you will die, but if by the Spirit you put to death the deeds of the body, you will live."),
        ("Hebrews 10:26", "For if we go on sinning deliberately after receiving the knowledge of the truth, there no longer remains a sacrifice for sins,"),
        ("Luke 13:5", "No, I tell you; but unless you repent, you will all likewise perish."),
        ("2 Peter 3:9", "The Lord is not slow to fulfill his promise as some count slowness, but is patient toward you, not wishing that any should perish, but that all should reach repentance."),
        ("Romans 6:20-23", "For when you were slaves of sin, you were free in regard to righteousness. But what fruit were you getting at that time from the things of which you are now ashamed? For the end of those things is death. But now that you have been set free from sin and have become slaves of God, the fruit you get leads to sanctification and its end, eternal life. For the wages of sin is death, but the free gift of God is eternal life in Christ Jesus our Lord."),
        ("Romans 10:13", "For everyone who calls on the name of the Lord will be saved."),
        ("Romans 5:9", "Since, therefore, we have now been justified by his blood, much more shall we be saved by him from the wrath of God."),
        ("Romans 12:1-2", "I appeal to you therefore, brothers, by the mercies of God, to present your bodies as a living sacrifice, holy and acceptable to God, which is your spiritual worship. Do not be conformed to this world, but be transformed by the renewal of your mind, that by testing you may discern what is the will of God, what is good and acceptable and perfect."),
        ("Philippians 3:10", "that I may know him and the power of his resurrection, and may share his sufferings, becoming like him in his death,"),
        ("Acts 2:38", "And Peter said to them, Repent and be baptized every one of you in the name of Jesus Christ for the forgiveness of your sins, and you will receive the gift of the Holy Spirit."),
        ("Luke 7:47", "Therefore I tell you, her sins, which are many, are forgiven—for she loved much. But he who is forgiven little, loves little."),
        ("Philippians 2:7-8", "but emptied himself, by taking the form of a servant, being born in the likeness of men. And being found in human form, he humbled himself by becoming obedient to the point of death, even death on a cross."),
        ("Proverbs 1:7", "The fear of the Lord is the beginning of knowledge; fools despise wisdom and instruction."),
        ("Proverbs 22:4", "The reward for humility and fear of the Lord is riches and honor and life."),
        ("2 Corinthians 5:18", "All this is from God, who through Christ reconciled us to himself and gave us the ministry of reconciliation;"),
        ("Psalms 68:19", "Blessed be the Lord, who daily bears us up; God is our salvation."),
        ("1 Peter 3:9", "Do not repay evil for evil or reviling for reviling, but on the contrary, bless, for to this you were called, that you may obtain a blessing."),
        ("Psalms 119:11", "I have stored up your word in my heart, that I might not sin against you."),
        ("Jeremiah 33:14", "Behold, the days are coming, declares the Lord, when I will fulfill the promise I made to the house of Israel and the house of Judah."),
        ("2 Timothy 2:15", "Do your best to present yourself to God as one approved, a worker who has no need to be ashamed, rightly handling the word of truth."),
        ("Matthew 21:43", "Therefore I tell you, the kingdom of God will be taken away from you and given to a people producing its fruits."),
        ("1 Corinthians 10:31", "So, whether you eat or drink, or whatever you do, do all to the glory of God."),
    ],
}

LOCATIONS = {

    # =========================================================================
    # STARTER VILLAGE
    # =========================================================================

    "town_square": {
        "name": "Town Square",
        "desc": "A cobblestone square with a chipped fountain at its center, several WANTED posters nailed to its base.",
        "exits": {"north": "city_gates", "south": "forest_trail", "east": "armory", "west": "tavern"},
    },
    "tavern": {
        "name": "The Split Flagon",
        "desc": "The whole room sits very still, watching the wolf in the corner.",
        "exits": {"east": "town_square", "down": "tavern_cellar"},
    },
    "tavern_cellar": {
        "name": "Tavern Cellar",
        "desc": "Mostly empty barrels, fresh bootprints in the dirt, and a LOOSE STONE with a cold draft behind it.",
        "exits": {"up": "tavern", "north": "smugglers_passage"},
    },
    "smugglers_passage": {
        "name": "Smugglers' Passage",
        "desc": "A low timbered tunnel stacked with crates stamped with the city's customs seal — each one slashed with a red X.",
        "exits": {"south": "tavern_cellar", "east": "old_quarter_alleys"},
    },
    "armory": {
        "name": "The Ashpike Armory",
        "desc": "The blacksmith keeps pausing to frown at a BROKEN SIGIL on her workbench — a noble crest, split clean in two.",
        "exits": {"west": "town_square"},
    },

    # =========================================================================
    # CAPITAL CITY
    # =========================================================================

    "city_gates": {
        "name": "City Gates",
        "desc": "One portcullis is raised, one is halfway down, and a guard is quietly writing certain names in a ledger.",
        "exits": {"south": "town_square", "north": "market_square", "east": "outer_canal"},
    },
    "market_square": {
        "name": "Market Square",
        "desc": "A chaotic commercial hub where a city inspector is arguing over a sealed crate nobody will open.",
        "exits": {"south": "city_gates", "north": "trading_hall", "east": "arcane_spire", "west": "flight_roost", "down": "canal_ways"},
    },
    "trading_hall": {
        "name": "The Trading Hall",
        "desc": "A roaring merchants' hall where someone has chalked a HANGMAN under the Guild seal and nobody is acknowledging it.",
        "exits": {"south": "market_square", "east": "guild_vault"},
    },
    "guild_vault": {
        "name": "The Guild Vault",
        "desc": "A room of trade ledgers under glass, one case standing open with its lock hasp snapped off and the ledger gone.",
        "exits": {"west": "trading_hall"},
    },
    "flight_roost": {
        "name": "Flight Roost",
        "desc": "Three hooded griffins wait on their platform while the flight master's LOGBOOK sits open, last entry mid-sentence.",
        "exits": {"east": "market_square", "north": "forge_district", "red_bird": "village_inn", "orange_bird": "watchtower", "blue_bird": "training_grounds"},
    },
    "old_quarter_alleys": {
        "name": "Old Quarter",
        "desc": "Narrow streets where a HOODED FIGURE has been following you for the last two blocks.",
        "exits": {"east": "forge_district", "north": "intelligence_hall", "west": "smugglers_passage"},
    },
    "intelligence_hall": {
        "name": "The Quiet Office",
        "desc": "A windowless room with a MAP on the wall — seven pins connected by red thread.",
        "exits": {"south": "old_quarter_alleys"},
    },
    "canal_ways": {
        "name": "The Undercity Canal",
        "desc": "Dark water lit by green lanterns, and a drifting unmanned boat carrying a LOCKED CHEST with air holes in the lid.",
        "exits": {"up": "market_square", "south": "harbor", "north": "arcane_spire"},
    },
    "arcane_spire": {
        "name": "The Arcane Spire",
        "desc": "The spire hums at a frequency you feel in your teeth; a notice on the unlocked door reads SUMMONING SUSPENDED PENDING INVESTIGATION.",
        "exits": {"west": "market_square", "south": "canal_ways", "in": "arcane_sanctum"},
    },
    "arcane_sanctum": {
        "name": "Arcane Sanctum",
        "desc": "A pretty sketchy room.",
        "exits": {"out": "arcane_spire"},
    },
    "forge_district": {
        "name": "The Forge District",
        "desc": "The smiths are working in unnatural silence, watched over by a ROYAL COMMISSION ORDER with a suspiciously double-pressed seal.",
        "exits": {"south": "flight_roost", "east": "barracks", "north": "royal_keep", "west": "old_quarter_alleys"},
    },
    "barracks": {
        "name": "The Barracks",
        "desc": "A duty roster on the wall has three names struck through in red, and one soldier is giving you a slow, deliberate shake of his head.",
        "exits": {"west": "forge_district"},
    },
    "royal_keep": {
        "name": "Royal Keep",
        "desc": "Every royal portrait smiles except the current monarch's, whose painted eyes are fixed on something just past the viewer.",
        "exits": {"south": "forge_district", "east": "inner_garden", "north": "throne_room"},
    },
    "throne_room": {
        "name": "Throne Chamber",
        "desc": "The CHANCELLOR is sitting on the throne doing paperwork and explains, without looking up, that the king has been resting for eleven days.",
        "exits": {"south": "royal_keep"},
    },
    "inner_garden": {
        "name": "Inner Garden",
        "desc": "An obsessively manicured garden with a message scratched into the sundial: MIDNIGHT. THE EAST GATE. COME ALONE.",
        "exits": {"west": "royal_keep"},
    },
    "harbor": {
        "name": "The Harbor",
        "desc": "Three ships moored, one flying no flag with its gangplank raised, and the lighthouse keeper waving urgently from the tower.",
        "exits": {"north": "canal_ways", "east": "lighthouse", "west": "flagless_ship"},
    },
    "lighthouse": {
        "name": "Lighthouse",
        "desc": "The keeper presses a SIGNAL CIPHER into your hands and says the flagless ship has been signalling the southern coast every night for a week.",
        "exits": {"west": "harbor"},
    },
    "flagless_ship": {
        "name": "The Unmarked Vessel",
        "desc": "A scrubbed-clean deck and a hold full of EMPTY CAGES, each large enough for a person, with a manifest listing the cargo as 'livestock.'",
        "exits": {"east": "harbor"},
    },
    "outer_canal": {
        "name": "Outer Canal Ring",
        "desc": "The city's outer waterway, where a lone inspector is crouched over a fresh CHALK OUTLINE on the towpath.",
        "exits": {"west": "city_gates", "north": "north_road"},
    },

    # =========================================================================
    # ROAD NORTH
    # =========================================================================

    "north_road": {
        "name": "The North Road",
        "desc": "A road that fades from cobblestone to dirt, passing a roadside shrine that has been smashed and its icon placed facing away.",
        "exits": {"south": "outer_canal", "north": "village_hub", "northeast": "road_checkpoint", "west": "garrison"},
    },
    "road_checkpoint": {
        "name": "Road Checkpoint",
        "desc": "Papers are checked for northbound travellers only, and a silent PRISONER in the cage beside the booth is mouthing something at you.",
        "exits": {"west": "north_road", "east": "eastern_road"},
    },

    # =========================================================================
    # VILLAGE HUB
    # =========================================================================

    "village_hub": {
        "name": "Millhaven Village",
        "desc": "A village built around a mill wheel that stopped turning for reasons the miller won't describe.",
        "exits": {"south": "north_road", "north": "forest_crossroads", "west": "village_inn", "east": "village_smithy"},
    },
    "village_inn": {
        "name": "The Millhaven Inn",
        "desc": "The innkeeper reaches for a HEALER'S SATCHEL every time the door opens; a guest upstairs hasn't come down in four days.",
        "exits": {"east": "village_hub", "up": "sealed_room", "bird": "flight_roost"},
    },
    "sealed_room": {
        "name": "The Locked Room",
        "desc": "Every surface is covered in the scholar's notes — star maps, dates, and the phrase 'IT MOVES WITH THE MOON' repeated a hundred times.",
        "exits": {"down": "village_inn"},
    },
    "village_smithy": {
        "name": "Orin's Smithy",
        "desc": "The smith has two missing fingers and has spent three weeks casting SILVER ARROWHEADS she only sells to people who 'look like they know what they're for.'",
        "exits": {"west": "village_hub", "north": "village_pond"},
    },
    "village_pond": {
        "name": "The Millpond",
        "desc": "The wheel is jammed with a BUNDLE OF RAGS that smells wrong and is far too heavy, and something under the water just blinked.",
        "exits": {"south": "village_smithy", "east": "farmland"},
    },
    "farmland": {
        "name": "Outer Farmland",
        "desc": "The northern crops have turned GREY — not dead, just drained of color — and the grey line moves a few inches south each day.",
        "exits": {"west": "village_pond", "north": "forest_crossroads"},
    },

    # =========================================================================
    # FOREST & CAVES
    # =========================================================================

    "forest_crossroads": {
        "name": "Forest Crossroads",
        "desc": "A signpost where every arm has been deliberately reversed — the bolts removed and replaced, not forced.",
        "exits": {"south": "village_hub", "north": "valley_approach", "east": "eastern_logging_yard", "west": "hall_path", "southwest": "clearwater_shore"},
    },
    "forest_trail": {
        "name": "Forest Trail",
        "desc": "A narrowing trail with methodical SCRATCH MARKS cut into the bark at eye height, all heading north.",
        "exits": {"north": "town_square", "east": "deep_forest"},
    },
    "deep_forest": {
        "name": "The Deep Wood",
        "desc": "No birdsong, massive old-growth trees, and CARVED SYMBOLS that all seem to face inward toward the cave.",
        "exits": {"west": "forest_trail", "east": "cave_mouth"},
    },
    "cave_mouth": {
        "name": "Cave Mouth",
        "desc": "Cold air breathes in and out of the cave in a slow rhythm, and just inside the entrance, animal BONES have been carefully arranged in a semicircle.",
        "exits": {"west": "deep_forest", "down": "cave_depths"},
    },
    "cave_depths": {
        "name": "The Hollow",
        "desc": "Blue-white crystals illuminate a STONE PLINTH with a six-fingered depression — recently emptied, the dust still disturbed.",
        "exits": {"up": "cave_mouth", "east": "underground_river"},
    },
    "underground_river": {
        "name": "Underground River",
        "desc": "Fast black water in a low tunnel, and a buckled LEATHER SATCHEL floating past — the river smells faintly of the sea.",
        "exits": {"west": "cave_depths", "east": "lakeshore"},
    },

    # =========================================================================
    # CENTRAL FOREST & LAKE
    # =========================================================================

    "lakeshore": {
        "name": "Lakeshore",
        "desc": "A perfectly still black lake with FRESH ROPE BURNS on the dock bollards, as if something very heavy was recently dragged in or out.",
        "exits": {"east": "lake_island", "north": "valley_approach", "west": "underground_river", "south": "spider_grove"},
    },
    "lake_island": {
        "name": "The Island Stones",
        "desc": "A ring of moon-phase standing stones surrounding a CENTER STONE whose inscription has been freshly chiselled off.",
        "exits": {"west": "lakeshore"},
    },
    "spider_grove": {
        "name": "The Grove",
        "desc": "Old yellowed webs hang between the trees, recently torn in places, and the shapes wrapped high in the branches are too large to be insects.",
        "exits": {"north": "lakeshore", "east": "eastern_logging_yard"},
    },
    "logging_camp": {
        "name": "Logging Camp",
        "desc": "Abandoned mid-shift — axes in stumps, porridge boiling over — and FOURTEEN PAIRS OF BOOTS lined up outside a bunkhouse with no one inside.",
        "exits": {"west": "valley_approach", "south": "spider_grove", "east": "eastern_logging_yard"},
    },

    # =========================================================================
    # EASTERN CAMPS
    # =========================================================================

    "eastern_road": {
        "name": "Eastern Road",
        "desc": "A mud-churned logging road where DRAG MARKS veer off into the trees to the north.",
        "exits": {"west": "road_checkpoint", "east": "eastern_logging_yard"},
    },
    "eastern_logging_yard": {
        "name": "Logging Yard",
        "desc": "The foreman sent his crew home at noon and won't say why, but he can't stop watching the treeline to the north.",
        "exits": {"west": "spider_grove", "north": "watchtower", "south": "eastern_road", "northwest": "logging_camp"},
    },
    "watchtower": {
        "name": "The Watchtower",
        "desc": "From the top, you can see a LARGE DARK SHAPE moving through the valley trees that is definitely not a shadow, and the signal fire hasn't been lit in days.",
        "exits": {"south": "eastern_logging_yard", "bird": "flight_roost"},
    },

    # =========================================================================
    # WESTERN GARRISON
    # =========================================================================

    "garrison": {
        "name": "Western Garrison",
        "desc": "A fort built for forty soldiers that currently holds nine, with the missing soldiers' personal effects still on their bunks.",
        "exits": {"east": "north_road", "west": "garrison_tower", "south": "harvest_fields"},
    },
    "garrison_tower": {
        "name": "Garrison Tower",
        "desc": "A command map covered in RED MARKS someone keeps updating, annotated in a second hand: 'DO NOT ENGAGE. OBSERVE ONLY.'",
        "exits": {"east": "garrison"},
    },
    "harvest_fields": {
        "name": "Harvest Fields",
        "desc": "Broad fields the workers abandon at dusk, dominated by a shack with shutters NAILED SHUT from the outside.",
        "exits": {"north": "garrison", "east": "forest_crossroads", "west": "farmstead_shack"},
    },
    "farmstead_shack": {
        "name": "The Nailed Shack",
        "desc": "Something inside is breathing slowly and patiently, and a note under the door reads: 'DO NOT OPEN. I PROMISE I AM SAFE.'",
        "exits": {"east": "harvest_fields"},
    },

    # =========================================================================
    # SOUTHERN DETOUR
    # =========================================================================

    "clearwater_shore": {
        "name": "Clearwater Shore",
        "desc": "A lake of unnatural clarity with a bottom covered in COINS arranged in rings — ancient and new mixed together.",
        "exits": {"northeast": "forest_crossroads", "south": "bandit_camp", "east": "clearwater_island"},
    },
    "clearwater_island": {
        "name": "The Coin Island",
        "desc": "A tiny island with a dry, stained STONE BOWL at its center — every coin in the lake is oriented to face it.",
        "exits": {"west": "clearwater_shore"},
    },
    "bandit_camp": {
        "name": "Bandit Camp",
        "desc": "Seven tents of terrified farmers-turned-bandits whose NERVOUS LEADER keeps glancing at the treeline and won't stop talking about what came through their village three weeks ago.",
        "exits": {"north": "clearwater_shore"},
    },

    # =========================================================================
    # NORTHERN VALLEY
    # =========================================================================

    "valley_approach": {
        "name": "Valley Approach",
        "desc": "A cold, narrowing valley that smells of burnt sweetness, its stone walls scored with CLAW MARKS far above head height.",
        "exits": {"south": "lakeshore", "north": "hall_path", "east": "logging_camp"},
    },
    "hall_path": {
        "name": "Hall Path",
        "desc": "A centuries-worn stone path hung with prayer flags that have all been REVERSED — symbols facing inward, which is inauspicious.",
        "exits": {"south": "valley_approach", "north": "hall", "east": "ridge_path", "west": "forest_crossroads"},
    },
    "hall": {
        "name": "The Hall",
        "desc": "A single man tends the gate.",
        "exits": {"south": "hall_path", "in": "hall_interior", "east": "training_grounds"},
    },
    "hall_interior": {
        "name": "Hall Interior",
        "desc": "Forty men seated in a circle talking, they sound very tired.",
        "exits": {"out": "hall"},
    },
    "training_grounds": {
        "name": "Training Grounds",
        "desc": "An empty weapon rack and a trail of DISTURBED EARTH heading north toward the mine.",
        "exits": {"west": "hall", "north": "ridge_mine_entrance", "bird": "flight_roost"},
    },
    "ridge_path": {
        "name": "Ridgeback Path",
        "desc": "A high ridge trail with a clear view of a DARK SHAPE slowly circling the hall compound below.",
        "exits": {"west": "hall_path", "north": "ridge_mine_entrance"},
    },
    "ridge_mine_entrance": {
        "name": "Ridge Mine — Entrance",
        "desc": "A large mine entrance stands open, leading down into darkness.",
        "exits": {"south": "ridge_path", "southwest": "training_grounds", "in": "ridge_mine_tunnels"},
    },
    "ridge_mine_tunnels": {
        "name": "Ridge Mine — Tunnels",
        "desc": "Tools dropped mid-use, lamps still burning at lowest wick, and a miner's name scratched into the wall above the words 'IT CAME FROM BELOW.'",
        "exits": {"out": "ridge_mine_entrance", "down": "ridge_mine_cavern"},
    },
    "ridge_mine_cavern": {
        "name": "The Deep Vein",
        "desc": "An ore vein that glows with an absence of light, a warrior's gear laid neatly nearby, and a crack in the floor that wasn't on any survey map.",
        "exits": {"up": "ridge_mine_tunnels"},
    },
}

NPCS = {
    "town_square": [
        {"id": "guard", "name": "Watch Guard", "dialogue": "Stay alert. Trouble's been brewing.", "hostile": False, "hp": 80, "atk": 14, "def": 8, "loot": []},
        {"id": "child", "name": "Friendly Child", "dialogue": "Hello there stranger.", "hostile": False, "hp": 5, "atk": 1, "def": 1, "loot": []},
    ],
    "tavern": [
        {"id": "nervous_bard", "name": "Nervous Bard", "dialogue": "I don't like wolves! ...and if you go below, look for the loose stone.", "hostile": False, "hp": 25, "atk": 2, "def": 1, "loot": []},
        {"id": "wolf", "name": "Grey Wolf", "dialogue": "*low growl*", "hostile": True, "hp": 15, "atk": 4, "def": 1, "loot": ["leather_wraps"]},
    ],
    "tavern_cellar": [
        {"id": "smuggler", "name": "Hidden Smuggler", "dialogue": "You weren't supposed to find this.", "hostile": True, "hp": 35, "atk": 8, "def": 3, "loot": ["rusty_dagger"]},
    ],
    "smugglers_passage": [
        {"id": "enforcer", "name": "Crate Enforcer", "dialogue": "Turn back. Last warning.", "hostile": True, "hp": 50, "atk": 12, "def": 5, "armor_break": 3, "loot": ["broken_sigil_fragment"]},
    ],
    "armory": [
        {"id": "blacksmith", "name": "Grim Blacksmith", "dialogue": "Steel doesn't lie. People do.", "hostile": False, "hp": 70, "atk": 12, "def": 8, "loot": []},
    ],

    "city_gates": [
        {"id": "gate_guard", "name": "Gate Guard", "dialogue": "Papers, now.", "hostile": False, "hp": 90, "atk": 16, "def": 10, "loot": []},
    ],
    "market_square": [
        {"id": "merchant", "name": "Merchant", "dialogue": "Buy or sell? Use 'buy <item>' or 'sell <item>'.", "hostile": False, "hp": 50, "atk": 2, "def": 5, "loot": []},
    ],
    "trading_hall": [
        {"id": "guild_merchant", "name": "Guild Merchant", "dialogue": "Business continues. Ignore the chalk.", "hostile": False, "hp": 40, "atk": 3, "def": 5, "loot": []},
    ],
    "guild_vault": [
        {"id": "vault_keeper", "name": "Vault Keeper", "dialogue": "One ledger missing. That's all.", "hostile": False, "hp": 45, "atk": 4, "def": 6, "loot": []},
    ],
    "flight_roost": [
        {"id": "flight_master", "name": "Flight Master", "dialogue": "Something's wrong with the routes.", "hostile": False, "hp": 35, "atk": 3, "def": 3, "loot": []},
    ],
    "old_quarter_alleys": [
        {"id": "hooded_stalker", "name": "Hooded Stalker", "dialogue": "...you've seen too much.", "hostile": True, "hp": 50, "atk": 14, "def": 4, "armor_break": 2, "loot": ["padded_vest"]},
    ],
    "intelligence_hall": [
        {"id": "silent_agent", "name": "Silent Agent", "dialogue": "You're not on the list.", "hostile": False, "hp": 80, "atk": 16, "def": 8, "loot": []},
    ],
    "canal_ways": [
        {"id": "canal_lurker", "name": "Canal Lurker", "dialogue": "*water sloshing*", "hostile": True, "hp": 35, "atk": 9, "def": 3, "poison": {'dmg': 3, 'duration': 3}, "loot": ["herb_bundle"]},
    ],
    "arcane_spire": [
        {"id": "apprentice", "name": "Arcane Apprentice", "dialogue": "The door answers to what it advertises. Summoning is suspended... officially.", "hostile": False, "hp": 30, "atk": 5, "def": 2, "loot": []},
    ],
    "arcane_sanctum": [
        {"id": "summoned_thing", "name": "Unstable Entity", "dialogue": "*distorted whisper*", "hostile": True, "hp": 600, "atk": 50, "def": 10, "lifesteal": 0.3, "loot": ["arcane_relic"]},
    ],
    "forge_district": [
        {"id": "silent_smith", "name": "Silent Smith", "dialogue": "...", "hostile": False, "hp": 80, "atk": 14, "def": 10, "loot": []},
        {"id": "wandering_merchant", "name": "Wandering Merchant", "dialogue": "Rare goods, rotating stock. Use 'buy <item>' or 'sell <item>'.", "hostile": False, "hp": 100, "atk": 5, "def": 10, "loot": []},
    ],
    "barracks": [
        {"id": "uneasy_soldier", "name": "Uneasy Soldier", "dialogue": "Don't ask questions.", "hostile": False, "hp": 90, "atk": 16, "def": 10, "loot": ["royal_seal"]},
    ],
    "royal_keep": [
        {"id": "royal_guard", "name": "Royal Guard", "dialogue": "State your business.", "hostile": False, "hp": 120, "atk": 22, "def": 14, "loot": []},
    ],
    "throne_room": [
        {"id": "chancellor", "name": "The Chancellor", "dialogue": "The king is resting.", "hostile": False, "hp": 100, "atk": 18, "def": 12, "loot": []},
    ],
    "inner_garden": [
        {"id": "garden_watcher", "name": "Garden Watcher", "dialogue": "Midnight comes.", "hostile": False, "hp": 35, "atk": 4, "def": 3, "loot": []},
    ],
    "harbor": [
        {"id": "dockhand", "name": "Panicked Dockhand", "dialogue": "That ship... it signals at night. Tell the keeper about the signals.", "hostile": False, "hp": 35, "atk": 3, "def": 3, "loot": []},
    ],
    "lighthouse": [
        {"id": "keeper", "name": "Lighthouse Keeper", "dialogue": "Take the cipher. Quickly.", "hostile": False, "hp": 30, "atk": 3, "def": 2, "loot": []},
    ],
    "flagless_ship": [
        {"id": "ship_raider", "name": "Ship Raider", "dialogue": "No witnesses.", "hostile": True, "hp": 75, "atk": 17, "def": 6, "armor_break": 4, "loot": ["short_sword"]},
    ],
    "outer_canal": [
        {"id": "city_inspector", "name": "Canal Inspector", "dialogue": "Another one... same marks.", "hostile": False, "hp": 40, "atk": 4, "def": 4, "loot": []},
    ],

    "north_road": [
        {"id": "road_wanderer", "name": "Road Wanderer", "dialogue": "Turn back while you can.", "hostile": True, "hp": 25, "atk": 6, "def": 2, "loot": ["leather_wraps"]},
    ],
    "road_checkpoint": [
        {"id": "checkpoint_guard", "name": "Checkpoint Guard", "dialogue": "Northbound only.", "hostile": False, "hp": 45, "atk": 5, "def": 4, "loot": []},
    ],

    "village_hub": [
        {"id": "miller", "name": "The Miller", "dialogue": "The wheel stopped... it just stopped.", "hostile": False, "hp": 35, "atk": 3, "def": 3, "loot": []},
    ],
    "village_inn": [
        {"id": "innkeeper", "name": "Worried Innkeeper", "dialogue": "Someone upstairs hasn't come down.", "hostile": False, "hp": 30, "atk": 2, "def": 3, "loot": []},
    ],
    "sealed_room": [
        {"id": "mad_scholar", "name": "Obsessed Scholar", "dialogue": "It moves with the moon.", "hostile": True, "hp": 500, "atk": 35, "def": 12, "lifesteal": 0.4, "loot": []},
    ],
    "village_smithy": [
        {"id": "orin", "name": "Orin the Smith", "dialogue": "Silver only. You understand.", "hostile": False, "hp": 80, "atk": 14, "def": 8, "loot": []},
    ],
    "village_pond": [
        {"id": "water_thing", "name": "Submerged Thing", "dialogue": "*blink*", "hostile": True, "hp": 65, "atk": 15, "def": 5, "poison": {'dmg': 4, 'duration': 4}, "loot": ["waterlogged_rag"]},
    ],
    "farmland": [
        {"id": "drained_farmer", "name": "Grey Farmer", "dialogue": "...it's spreading.", "hostile": True, "hp": 45, "atk": 10, "def": 3, "lifesteal": 0.5, "loot": ["cloth_hood"]},
    ],

    "forest_crossroads": [
        {"id": "lost_traveler", "name": "Lost Traveler", "dialogue": "The signs... they changed.", "hostile": False, "hp": 30, "atk": 3, "def": 2, "loot": []},
    ],
    "forest_trail": [
        {"id": "wolf2", "name": "Grey Wolf", "dialogue": "*low growl*", "hostile": True, "hp": 20, "atk": 6, "def": 2, "loot": ["leather_wraps"]},
    ],
    "deep_forest": [
        {"id": "forest_stalker", "name": "Forest Stalker", "dialogue": "You don't belong here.", "hostile": True, "hp": 80, "atk": 18, "def": 7, "armor_break": 3, "loot": ["hunter_bow"]},
        {"id": "wolf3", "name": "Grey Wolf", "dialogue": "*low growl*", "hostile": True, "hp": 20, "atk": 6, "def": 2, "loot": ["siege_hammer"]},
    ],
    "cave_mouth": [
        {"id": "bone_watcher", "name": "Bone Watcher", "dialogue": "*silent stare*", "hostile": True, "hp": 70, "atk": 16, "def": 6, "loot": ["wooden_shield"]},
    ],
    "cave_depths": [
        {"id": "hollow_guardian", "name": "Hollow Guardian", "dialogue": "*resonant hum*", "hostile": True, "hp": 800, "atk": 40, "def": 15, "lifesteal": 0.2, "loot": ["fortress_shield"]},
        {"id": "bone_watcher2", "name": "Bone Watcher", "dialogue": "*silent stare*", "hostile": True, "hp": 70, "atk": 16, "def": 6, "loot": ["blunt_mace"]},
    ],
    "underground_river": [
        {"id": "river_wraith", "name": "River Wraith", "dialogue": "*whispering current*", "hostile": True, "hp": 100, "atk": 24, "def": 8, "lifesteal": 0.5, "loot": ["silver_staff"]},
    ],

    "lakeshore": [
        {"id": "dock_watcher", "name": "Dock Watcher", "dialogue": "Something was dragged here.", "hostile": False, "hp": 35, "atk": 4, "def": 3, "loot": []},
    ],
    "lake_island": [
        {"id": "stone_keeper", "name": "Stone Keeper", "dialogue": "The center stone was taken.", "hostile": True, "hp": 110, "atk": 26, "def": 9, "armor_break": 5, "loot": ["tower_shield"]},
        {"id": "giant_spider", "name": "Grove Spider", "dialogue": "*chittering*", "hostile": True, "hp": 70, "atk": 14, "def": 5, "poison": {'dmg': 4, 'duration': 3}, "loot": ["oak_staff"]},
    ],
    "spider_grove": [
        {"id": "giant_spider2", "name": "Grove Spider", "dialogue": "*chittering*", "hostile": True, "hp": 55, "atk": 11, "def": 4, "poison": {'dmg': 3, 'duration': 3}, "loot": ["coin_charm"]},
        {"id": "giant_spider3", "name": "Grove Spider", "dialogue": "*chittering*", "hostile": True, "hp": 55, "atk": 11, "def": 4, "poison": {'dmg': 3, 'duration': 3}, "loot": ["rag_hood"]},
        {"id": "giant_spider4", "name": "Grove Spider", "dialogue": "*chittering*", "hostile": True, "hp": 55, "atk": 11, "def": 4, "poison": {'dmg': 3, 'duration': 3}, "loot": ["leather_wraps"]},
    ],
    "logging_camp": [
        {"id": "crazy_worker", "name": "Crazy Worker", "dialogue": "...we left the boots...", "hostile": True, "hp": 45, "atk": 11, "def": 3, "loot": ["old_hammer"]},
        {"id": "giant_spider5", "name": "Grove Spider", "dialogue": "*chittering*", "hostile": True, "hp": 55, "atk": 11, "def": 4, "poison": {'dmg': 3, 'duration': 3}, "loot": ["acorn"]},
    ],

    "eastern_road": [
        {"id": "road_raider", "name": "Road Raider", "dialogue": "Easy pickings.", "hostile": True, "hp": 50, "atk": 12, "def": 4, "loot": ["iron_shield"]},
        {"id": "wolf4", "name": "Grey Wolf", "dialogue": "*low growl*", "hostile": True, "hp": 22, "atk": 7, "def": 2, "loot": ["simple_ring"]},
    ],
    "eastern_logging_yard": [
        {"id": "shaken_foreman", "name": "Shaken Foreman", "dialogue": "It’s still out there.", "hostile": False, "hp": 35, "atk": 4, "def": 3, "loot": []},
    ],
    "watchtower": [
        {"id": "tower_scout", "name": "Tower Scout", "dialogue": "It's moving again.", "hostile": False, "hp": 35, "atk": 5, "def": 3, "loot": ["royal_plate"]},
    ],

    "garrison": [
        {"id": "garrison_captain", "name": "Garrison Captain", "dialogue": "We lost contact with the others.", "hostile": False, "hp": 100, "atk": 20, "def": 12, "loot": []},
    ],
    "garrison_tower": [
        {"id": "map_keeper", "name": "Map Keeper", "dialogue": "Observe only.", "hostile": False, "hp": 40, "atk": 4, "def": 4, "loot": []},
    ],
    "harvest_fields": [
        {"id": "field_watcher", "name": "Field Watcher", "dialogue": "We leave at dusk.", "hostile": False, "hp": 35, "atk": 4, "def": 3, "loot": []},
    ],
    "farmstead_shack": [
        {"id": "contained_thing", "name": "Contained Thing", "dialogue": "I am safe.", "hostile": True, "hp": 100, "atk": 22, "def": 8, "poison": {'dmg': 5, 'duration': 4}, "loot": ["bulwark_amulet"]},
    ],

    "clearwater_shore": [
        {"id": "coin_collector", "name": "Coin Collector", "dialogue": "They all point to it.", "hostile": False, "hp": 35, "atk": 3, "def": 3, "loot": ["ancient_coin"]},
        {"id": "giant_spider6", "name": "Grove Spider", "dialogue": "*chittering*", "hostile": True, "hp": 55, "atk": 11, "def": 4, "poison": {'dmg': 3, 'duration': 3}, "loot": ["ancient_coin"]},
    ],
    "clearwater_island": [
        {"id": "ritual_keeper", "name": "Ritual Keeper", "dialogue": "The bowl must be filled.", "hostile": True, "hp": 80, "atk": 18, "def": 7, "lifesteal": 0.3, "loot": ["big_book"]},
        {"id": "wolf5", "name": "Grey Wolf", "dialogue": "*low growl*", "hostile": True, "hp": 22, "atk": 7, "def": 2, "loot": ["minor_potion"]},
    ],
    "bandit_camp": [
        {"id": "bandit_leader", "name": "Bandit Leader", "dialogue": "You don't understand what came through here.", "hostile": True, "hp": 200, "atk": 30, "def": 14, "armor_break": 8, "loot": ["dual_blades"]},
        {"id": "bandit", "name": "Bandit", "dialogue": "You're in trouble now.", "hostile": True, "hp": 90, "atk": 22, "def": 8, "armor_break": 4, "loot": ["chain_vest"]},
        {"id": "bandit2", "name": "Bandit", "dialogue": "You're in trouble now.", "hostile": True, "hp": 90, "atk": 22, "def": 8, "armor_break": 4, "loot": ["studded_leather"]},
    ],

    "valley_approach": [
        {"id": "valley_beast", "name": "Valley Beast", "dialogue": "*low rumble*", "hostile": True, "hp": 120, "atk": 24, "def": 10, "armor_break": 5, "loot": ["scouts_mail"]},
    ],
    "hall_path": [
        {"id": "path_hermit", "name": "Path Hermit", "dialogue": "They turned the symbols inward.", "hostile": False, "hp": 35, "atk": 4, "def": 3, "loot": []},
        {"id": "valley_beast2", "name": "Valley Beast", "dialogue": "*low rumble*", "hostile": True, "hp": 120, "atk": 24, "def": 10, "armor_break": 5, "loot": ["war_mace"]},
    ],
    "hall": [
        {"id": "gate_man", "name": "Gate Man", "dialogue": "We like food. Only those who understand may enter.", "hostile": False, "hp": 80, "atk": 14, "def": 8, "loot": []},
    ],
    "hall_interior": [
        {"id": "still_man", "name": "Still Man", "dialogue": "...", "hostile": False, "hp": 90, "atk": 16, "def": 10, "loot": []},
    ],
    "training_grounds": [
        {"id": "weapon_spirit", "name": "Weapon Spirit", "dialogue": "*echoing clash*", "hostile": True, "hp": 100, "atk": 22, "def": 8, "armor_break": 5, "loot": ["steel_sword"]},
        {"id": "weapon_spirit2", "name": "Weapon Spirit", "dialogue": "*echoing clash*", "hostile": True, "hp": 100, "atk": 22, "def": 8, "armor_break": 5, "loot": ["shiny_vestments"]},
    ],
    "ridge_path": [
        {"id": "ridge_watcher", "name": "Ridge Watcher", "dialogue": "It's circling.", "hostile": False, "hp": 40, "atk": 5, "def": 4, "loot": []},
        {"id": "valley_beast3", "name": "Valley Beast", "dialogue": "*low rumble*", "hostile": True, "hp": 120, "atk": 24, "def": 10, "armor_break": 5, "loot": ["plate_armor"]},
    ],
    "ridge_mine_entrance": [
        {"id": "fallen_man", "name": "Fallen Man", "dialogue": "*strained breath*", "hostile": True, "hp": 110, "atk": 25, "def": 10, "armor_break": 6, "loot": ["sparking_pendant"]},
    ],
    "ridge_mine_tunnels": [
        {"id": "deep_miner", "name": "Corrupted Miner", "dialogue": "It came from below.", "hostile": True, "hp": 90, "atk": 20, "def": 8, "armor_break": 4, "loot": ["marked_map"]},
        {"id": "deep_miner2", "name": "Corrupted Miner", "dialogue": "It came from below.", "hostile": True, "hp": 90, "atk": 20, "def": 8, "armor_break": 4, "loot": ["marked_map"]},
    ],
    "ridge_mine_cavern": [
        {"id": "void_entity", "name": "Void Entity", "dialogue": "*silence*", "hostile": True, "hp": 1200, "atk": 65, "def": 30, "lifesteal": 0.25, "loot": ["void_blade"]},
    ],
}

QUESTS = {
    "guard": {
        "quest_id": "guard_stalker",
        "name": "Alley Threat",
        "desc": "A hooded figure has been stalking citizens in the Old Quarter. Eliminate them.",
        "type": "kill", "target": "hooded_stalker", "count": 1,
        "xp_reward": 75, "gold_reward": 20
    },
    "child": {
        "quest_id": "for_the_children",
        "name": "For The Children",
        "desc": "The wolf in the tavern is so mean. I wish someone could help.",
        "type": "kill", "target": "wolf", "count": 1,
        "xp_reward": 60, "gold_reward": 15
    },
    "nervous_bard": {
        "quest_id": "bard_whispers",
        "name": "Echoes Below",
        "desc": "Go into the Smugglers' Passage and return alive. Tell me what you hear.",
        "type": "location", "target": "smugglers_passage", "count": 1,
        "xp_reward": 50, "gold_reward": 15
    },
    "blacksmith": {
        "quest_id": "smith_sigil",
        "name": "Broken Crest",
        "desc": "Find 2 Broken Sigil Fragments from the smugglers beneath the city.",
        "type": "item", "target": "broken_sigil_fragment", "count": 2,
        "xp_reward": 100, "gold_reward": 30
    },
    "gate_guard": {
        "quest_id": "gate_raiders",
        "name": "Harbor Raiders",
        "desc": "Clear out the raider on the unmarked ship.",
        "type": "kill", "target": "ship_raider", "count": 1,
        "xp_reward": 120, "gold_reward": 40
    },
    "inspector": {
        "quest_id": "inspector_crate",
        "name": "Sealed Secrets",
        "desc": "Investigate the Guild Vault and report back.",
        "type": "location", "target": "guild_vault", "count": 1,
        "xp_reward": 100, "gold_reward": 50
    },
    "vault_keeper": {
        "quest_id": "vault_thief",
        "name": "Vault Breach",
        "desc": "Eliminate whoever stole the ledger.",
        "type": "kill", "target": "mad_scholar", "count": 1,
        "xp_reward": 200, "gold_reward": 75, "item_reward": "vault_key"
    },
    "flight_master": {
        "quest_id": "flight_logs",
        "name": "Broken Routes",
        "desc": "Check the Outer Canal for signs of disruption.",
        "type": "location", "target": "outer_canal", "count": 1,
        "xp_reward": 80, "gold_reward": 25
    },
    "silent_agent": {
        "quest_id": "agent_thread",
        "name": "Seven Pins",
        "desc": "Visit the Arcane Sanctum and confirm the disturbance.",
        "type": "location", "target": "arcane_sanctum", "count": 1,
        "xp_reward": 100, "gold_reward": 40
    },
    "apprentice": {
        "quest_id": "apprentice_entity",
        "name": "Unstable Summon",
        "desc": "Destroy the entity inside the sanctum, and receive a great reward.",
        "type": "kill", "target": "summoned_thing", "count": 1,
        "xp_reward": 800, "gold_reward": 200, "item_reward": "home_stone"
    },
    "silent_smith": {
        "quest_id": "smith_order",
        "name": "Royal Order",
        "desc": "Bring 2 Royal Seals from the Barracks.",
        "type": "item", "target": "royal_seal", "count": 2,
        "xp_reward": 120, "gold_reward": 40
    },
    "uneasy_soldier": {
        "quest_id": "soldier_missing",
        "name": "Missing Brothers",
        "desc": "Search the Western Garrison.",
        "type": "location", "target": "garrison", "count": 1,
        "xp_reward": 100, "gold_reward": 35
    },
    "royal_guard": {
        "quest_id": "royal_security",
        "name": "Heroes Needed",
        "desc": "Eliminate the figure deep in the caves.",
        "type": "kill", "target": "hollow_guardian", "count": 1,
        "xp_reward": 1500, "gold_reward": 500, "item_reward": "dragon_bone_blade"
    },
    "chancellor": {
        "quest_id": "chancellor_watch",
        "name": "Eyes on the Prize",
        "desc": "Recapture the training grounds.",
        "type": "kill", "target": "weapon_spirit", "count": 5,
        "xp_reward": 250, "gold_reward": 80
    },
    "dockhand": {
        "quest_id": "dock_signal",
        "name": "Night Signals",
        "desc": "Visit the Lighthouse and confirm the signals.",
        "type": "location", "target": "lighthouse", "count": 1,
        "xp_reward": 80, "gold_reward": 25
    },
    "keeper": {
        "quest_id": "keeper_ship",
        "name": "What Is That?",
        "desc": "Clean out the canal.",
        "type": "kill", "target": "canal_lurker", "count": 1,
        "xp_reward": 120, "gold_reward": 35
    },
    "city_inspector": {
        "quest_id": "canal_body",
        "name": "Loose Ends",
        "desc": "Apologize to the village smithy for me.",
        "type": "location", "target": "village_smithy", "count": 1,
        "xp_reward": 100, "gold_reward": 30
    },
    "road_wanderer": {
        "quest_id": "wanderer_warning",
        "name": "Watch Out!",
        "desc": "There are too many spiders in these woods.",
        "type": "kill", "target": "giant_spider", "count": 10,
        "xp_reward": 200, "gold_reward": 60
    },
    "checkpoint_guard": {
        "quest_id": "checkpoint_bandits",
        "name": "Road Safety",
        "desc": "Eliminate 6 road raiders.",
        "type": "kill", "target": "road_raider", "count": 6,
        "xp_reward": 180, "gold_reward": 50
    },
    "miller": {
        "quest_id": "miller_wheel",
        "name": "Broken Wheel",
        "desc": "Bring 3 Waterlogged Rags from the pond.",
        "type": "item", "target": "waterlogged_rag", "count": 3,
        "xp_reward": 150, "gold_reward": 50
    },
    "innkeeper": {
        "quest_id": "inn_room",
        "name": "What's That Roaring Sound?",
        "desc": "Find the underground river.",
        "type": "location", "target": "underground_river", "count": 1,
        "xp_reward": 120, "gold_reward": 40
    },
    "orin": {
        "quest_id": "orin_silver",
        "name": "Silver Eyes",
        "desc": "Bring me 5 Silver Ore.",
        "type": "item", "target": "silver_ore", "count": 5,
        "xp_reward": 250, "gold_reward": 80, "item_reward": "silver_glasses"
    },
    "lost_traveler": {
        "quest_id": "traveler_signs",
        "name": "Wrong Paths",
        "desc": "Can you see in the dark?",
        "type": "location", "target": "ridge_mine_entrance", "count": 1,
        "xp_reward": 150, "gold_reward": 50
    },
    "dock_watcher": {
        "quest_id": "dock_drag",
        "name": "Dragged Below",
        "desc": "Clear out the Lake Island.",
        "type": "kill", "target": "stone_keeper", "count": 3,
        "xp_reward": 300, "gold_reward": 100
    },
    "shaken_foreman": {
        "quest_id": "foreman_shape",
        "name": "The Shack Is Not Safe",
        "desc": "If you find a shack, it is not safe.",
        "type": "kill", "target": "contained_thing", "count": 1,
        "xp_reward": 250, "gold_reward": 80
    },
    "tower_scout": {
        "quest_id": "scout_beast",
        "name": "Moving Shadows",
        "desc": "Kill the Valley Beasts.",
        "type": "kill", "target": "valley_beast", "count": 5,
        "xp_reward": 350, "gold_reward": 120
    },
    "garrison_captain": {
        "quest_id": "captain_missing",
        "name": "I'm Sick Of These Wolves",
        "desc": "I want them gone.",
        "type": "kill", "target": "wolf", "count": 20,
        "xp_reward": 400, "gold_reward": 150, "item_reward": "command_seal"
    },
    "map_keeper": {
        "quest_id": "map_marks",
        "name": "Red Marks",
        "desc": "Bring 3 Marked Maps from the tunnels.",
        "type": "item", "target": "marked_map", "count": 5,
        "xp_reward": 300, "gold_reward": 100
    },
    "field_watcher": {
        "quest_id": "field_shack",
        "name": "The River",
        "desc": "Eliminate the river wraith.",
        "type": "kill", "target": "river_wraith", "count": 1,
        "xp_reward": 250, "gold_reward": 80
    },
    "coin_collector": {
        "quest_id": "coins_rings",
        "name": "Sunken Rings",
        "desc": "Collect 6 Ancient Coins from the shore.",
        "type": "item", "target": "ancient_coin", "count": 6,
        "xp_reward": 300, "gold_reward": 120
    },
    "path_hermit": {
        "quest_id": "hermit_path",
        "name": "Bad Vibes",
        "desc": "Visit the dark, dark cavern.",
        "type": "location", "target": "ridge_mine_cavern", "count": 1,
        "xp_reward": 200, "gold_reward": 75
    },
    "gate_man": {
        "quest_id": "man_food",
        "name": "Clear Out The Cave",
        "desc": "The miners went crazy.",
        "type": "kill", "target": "deep_miner", "count": 8,
        "xp_reward": 500, "gold_reward": 200
    },
    "ridge_watcher": {
        "quest_id": "ridge_circle",
        "name": "Circling Darkness",
        "desc": "It's deep in the caves...",
        "type": "kill", "target": "void_entity", "count": 1,
        "xp_reward": 2000, "gold_reward": 750
    },
}

EQUIP_SLOTS = ["armor", "weapon", "misc"]
ITEM_DEFS = {

    # =========================
    # ETC
    # =========================

    "broken_sigil_fragment": {"slot": "backpack", "atk": 0, "def": 0, "gold": 3},
    "vault_key": {"slot": "backpack", "atk": 0, "def": 0, "gold": 1},
    "royal_seal": {"slot": "backpack", "atk": 0, "def": 0, "gold": 5},
    "waterlogged_rag": {"slot": "backpack", "atk": 0, "def": 0, "gold": 1},
    "marked_map": {"slot": "backpack", "atk": 0, "def": 0, "gold": 1},
    "command_seal": {"slot": "backpack", "atk": 0, "def": 0, "gold": 10},
    "field_medallion": {"slot": "backpack", "atk": 0, "def": 0, "gold": 10}, # this
    "ancient_coin": {"slot": "backpack", "atk": 0, "def": 0, "gold": 2},
    "old_key": {"slot": "backpack", "atk": 0, "def": 0, "gold": 5},
    "pebble": {"slot": "backpack", "atk": 0, "def": 0, "gold": 0},
    "silver_ore": {"slot": "backpack", "atk": 0, "def": 0, "gold": 30},
    
    # =========================
    # STARTER / LOW TIER
    # =========================

    "rusty_dagger": {"slot": "weapon", "atk": 4, "def": 0, "gold": 8, "cooldown": 1},
    "cracked_staff": {"slot": "weapon", "atk": 2, "def": 0, "gold": 10, "cooldown": 2, "wtype": "heal", "heal": 14},
    "wooden_shield": {"slot": "armor", "atk": 0, "def": 4, "gold": 12, "taunt": 3},

    "stale_bread": {"slot": "backpack", "atk": 0, "def": 0, "gold": 2, "use": {"type": "heal", "value": 10}},
    "minor_potion": {"slot": "backpack", "atk": 0, "def": 0, "gold": 8, "use": {"type": "heal", "value": 25}},
    "herb_bundle": {"slot": "backpack", "atk": 0, "def": 0, "gold": 6, "use": {"type": "hot", "value": 4, "duration": 5, "tick": 1}},

    "cloth_hood": {"slot": "armor", "atk": 0, "def": 3, "gold": 6},
    "simple_ring": {"slot": "misc", "atk": 1, "def": 0, "gold": 10},

    "reforged_blade": {"slot": "weapon", "atk": 6, "def": 0, "gold": 9, "cooldown": 1},
    "steel_spear": {"slot": "weapon", "atk": 7, "def": 0, "gold": 12, "cooldown": 2},

    "silver_glasses": {"slot": "misc", "atk": 0, "def": 2, "gold": 20},

    # =========================
    # EARLY GAME DPS
    # =========================

    "iron_dagger": {"slot": "weapon", "atk": 7, "def": 0, "gold": 20, "cooldown": 1, "wtype": "crit", "skill_cd": 8},
    "short_sword": {"slot": "weapon", "atk": 9, "def": 0, "gold": 30, "cooldown": 2, "wtype": "crit", "skill_cd": 4},
    "hunter_bow": {"slot": "weapon", "atk": 12, "def": 0, "gold": 45, "cooldown": 4, "wtype": "crit", "skill_cd": 12},
    "rusty_sword": {"slot": "weapon", "atk": 4, "def": 0, "gold": 45, "cooldown": 1, "wtype": "crit", "skill_cd": 9},
    "old_hammer": {"slot": "weapon", "atk": 8, "def": 2, "gold": 45, "cooldown": 4, "wtype": "crit", "skill_cd": 8},
    
    "tempered_armor": {"slot": "armor", "atk": 0, "def": 6, "gold": 15},
    "padded_vest": {"slot": "armor", "atk": 0, "def": 3, "gold": 5},
    "leather_wraps": {"slot": "armor", "atk": 0, "def": 4, "gold": 8},
    "old_ring": {"slot": "misc", "atk": 0, "def": 1, "gold": 20},

    # =========================
    # EARLY GAME HEALER
    # =========================

    "oak_staff": {"slot": "weapon", "atk": 4, "def": 0, "gold": 25, "cooldown": 3, "wtype": "heal", "heal": 22},
    "short_stick": {"slot": "weapon", "atk": 2, "def": 0, "gold": 30, "cooldown": 2, "wtype": "heal", "heal": 15},

    "beast_horn": {"slot": "armor", "atk": 0, "def": 5, "gold": 50, "cooldown": 2, "wtype": "heal", "heal": 8},
    "coin_charm": {"slot": "misc", "atk": 0, "def": 3, "gold": 40, "cooldown": 2, "wtype": "heal", "heal": 5},
    "acorn": {"slot": "misc", "atk": 0, "def": 2, "gold": 1, "cooldown": 1, "wtype": "heal", "heal": 4},

    "long_robe": {"slot": "armor", "atk": 0, "def": 6, "gold": 80, "cooldown": 4, "wtype": "heal", "heal": 6},
    "rag_hood": {"slot": "armor", "atk": 0, "def": 2, "gold": 20, "cooldown": 1, "wtype": "heal", "heal": 2},

    # =========================
    # EARLY GAME TANK
    # =========================

    "iron_shield": {"slot": "armor", "atk": 0, "def": 8, "gold": 30, "taunt": 5},
    "chain_vest": {"slot": "armor", "atk": 0, "def": 7, "gold": 28},
    "guard_amulet": {"slot": "misc", "atk": 0, "def": 4, "gold": 35, "taunt": 3},
    "blunt_mace": {"slot": "weapon", "atk": 6, "def": 0, "gold": 25, "cooldown": 2, "taunt": 4},

    # =========================
    # MID GAME DPS
    # =========================

    "steel_sword": {"slot": "weapon", "atk": 14, "def": 0, "gold": 70, "cooldown": 2, "wtype": "crit", "skill_cd": 12},
    "longbow": {"slot": "weapon", "atk": 16, "def": 0, "gold": 85, "cooldown": 4, "wtype": "crit", "skill_cd": 14},
    "dual_blades": {"slot": "weapon", "atk": 13, "def": 0, "gold": 95, "cooldown": 1, "wtype": "crit", "skill_cd": 10},
    
    "great_sword": {"slot": "weapon", "atk": 18, "def": 0, "gold": 90, "cooldown": 4, "wtype": "crit", "skill_cd": 15},
    "composite_bow": {"slot": "weapon", "atk": 14, "def": 0, "gold": 100, "cooldown": 3, "wtype": "crit", "skill_cd": 10},

    "studded_leather": {"slot": "armor", "atk": 0, "def": 7, "gold": 40},
    "scouts_mail": {"slot": "armor", "atk": 0, "def": 10, "gold": 45},
    "copper_ring": {"slot": "misc", "atk": 2, "def": 3, "gold": 60},

    # =========================
    # MID GAME HEALER
    # =========================

    "silver_staff": {"slot": "weapon", "atk": 4, "def": 0, "gold": 75, "cooldown": 4, "wtype": "heal", "heal": 45},
    "big_book": {"slot": "weapon", "atk": 3, "def": 0, "gold": 80, "cooldown": 3, "wtype": "heal", "heal": 38},
    "glowing_robe": {"slot": "armor", "atk": 0, "def": 9, "gold": 70, "cooldown": 4, "wtype": "heal", "heal": 12},
    "lyre": {"slot": "misc", "atk": 10, "def": 5, "gold": 125, "cooldown": 3, "wtype": "heal", "heal": 60},

    # =========================
    # MID GAME TANK
    # =========================

    "tower_shield": {"slot": "armor", "atk": 0, "def": 13, "gold": 90, "taunt": 7},
    "plate_armor": {"slot": "armor", "atk": 0, "def": 12, "gold": 85},
    "warden_ring": {"slot": "misc", "atk": 0, "def": 7, "gold": 70, "taunt": 4},
    "war_mace": {"slot": "weapon", "atk": 9, "def": 0, "gold": 75, "cooldown": 3, "taunt": 6},

    # =========================
    # END GAME DPS
    # =========================

    "runed_blade": {"slot": "weapon", "atk": 20, "def": 0, "gold": 140, "cooldown": 3, "wtype": "crit", "skill_cd": 15},
    "war_bow": {"slot": "weapon", "atk": 24, "def": 0, "gold": 160, "cooldown": 4, "wtype": "crit", "skill_cd": 18},
    "shadow_daggers": {"slot": "weapon", "atk": 18, "def": 0, "gold": 150, "cooldown": 1, "wtype": "crit", "skill_cd": 12},
    
    "dragon_bone_blade": {"slot": "weapon", "atk": 22, "def": 0, "gold": 250, "cooldown": 2, "wtype": "crit", "skill_cd": 5},
    "star_metal_hammer": {"slot": "weapon", "atk": 30, "def": 0, "gold": 200, "cooldown": 10, "wtype": "crit", "skill_cd": 18},

    "hardened_mail": {"slot": "armor", "atk": 0, "def": 14, "gold": 120},
    "stone_ring": {"slot": "misc", "atk": 0, "def": 10, "gold": 130},

    # =========================
    # END GAME HEALER
    # =========================

    "archon_staff": {"slot": "weapon", "atk": 5, "def": 0, "gold": 150, "cooldown": 5, "wtype": "heal", "heal": 70},
    "big_stick": {"slot": "weapon", "atk": 4, "def": 0, "gold": 140, "cooldown": 4, "wtype": "heal", "heal": 60},
    "shiny_vestments": {"slot": "armor", "atk": 0, "def": 14, "gold": 135, "cooldown": 5, "wtype": "heal", "heal": 28},
    "sparking_pendant": {"slot": "misc", "atk": 0, "def": 8, "gold": 125, "cooldown": 4, "wtype": "heal", "heal": 35},

    # =========================
    # END GAME TANK
    # =========================

    "fortress_shield": {"slot": "armor", "atk": 0, "def": 20, "gold": 160, "taunt": 10},
    "royal_plate": {"slot": "armor", "atk": 0, "def": 18, "gold": 150},
    "bulwark_amulet": {"slot": "misc", "atk": 0, "def": 10, "gold": 140, "taunt": 7},
    "siege_hammer": {"slot": "weapon", "atk": 14, "def": 0, "gold": 145, "cooldown": 4, "taunt": 9},

    # =========================
    # CONSUMABLES (SCALING)
    # =========================

    "greater_potion": {"slot": "backpack", "atk": 0, "def": 0, "gold": 40, "use": {"type": "heal", "value": 75}},
    "elixir_of_strength": {"slot": "backpack", "atk": 0, "def": 0, "gold": 50, "use": {"type": "atk_buff", "value": 6, "duration": 10}},
    "elixir_of_guarding": {"slot": "backpack", "atk": 0, "def": 0, "gold": 50, "use": {"type": "def_buff", "value": 6, "duration": 10}},
    "regen_draught": {"slot": "backpack", "atk": 0, "def": 0, "gold": 45, "use": {"type": "hot", "value": 8, "duration": 8, "tick": 1}},

    # =========================
    # RARE / SPECIAL
    # =========================

    "home_stone": {"slot": "backpack", "atk": 0, "def": 0, "gold": 200, "use": {"type": "teleport", "target": "market_square"}},
    "arcane_relic": {"slot": "misc", "atk": 2, "def": 5, "gold": 20},
    "void_blade": {"slot": "weapon", "atk": 28, "def": 0, "gold": 250, "cooldown": 4, "wtype": "crit", "skill_cd": 20},
    "torch": {"slot": "misc", "atk": 0, "def": 4, "gold": 15},

}

DEFAULT_ITEMS = {

    # =========================
    # STARTER VILLAGE / CITY CORE
    # =========================

    "town_square": ["rusty_dagger", "old_key", "cloth_hood"],
    "tavern": ["stale_bread", "minor_potion", "herb_bundle", "torch"],
    "tavern_cellar": ["pebble"],
    "smugglers_passage": ["iron_dagger", "simple_ring"],
    "armory": ["short_sword", "wooden_shield", "chain_vest"],

    # =========================
    # CAPITAL CITY
    # =========================

    "city_gates": ["minor_potion"],
    "market_square": ["stale_bread", "minor_potion", "herb_bundle"],
    "trading_hall": ["simple_ring", "cloth_hood"],
    "guild_vault": ["greater_potion"],
    "flight_roost": ["torch"],
    "old_quarter_alleys": ["minor_potion"],
    "intelligence_hall": ["simple_ring"],
    "canal_ways": ["minor_potion", "pebble"],
    "arcane_spire": ["herb_bundle"],
    "arcane_sanctum": ["torch"],
    "forge_district": ["steel_sword"],
    "barracks": ["royal_seal"],
    "royal_keep": ["minor_potion"],
    "throne_room": ["stone_ring"],
    "inner_garden": ["regen_draught"],
    "harbor": ["minor_potion"],
    "lighthouse": ["pebble"],
    "flagless_ship": ["stale_bread"],
    "outer_canal": ["herb_bundle", "minor_potion"],

    # =========================
    # ROAD NORTH / VILLAGE
    # =========================

    "north_road": ["iron_dagger", "stale_bread"],
    "road_checkpoint": ["pebble"],

    "village_hub": ["stale_bread"],
    "village_inn": ["minor_potion", "herb_bundle"],
    "sealed_room": ["short_stick"],
    "village_smithy": ["iron_shield"],
    "village_pond": ["pebble"],
    "farmland": ["stale_bread", "herb_bundle"],

    # =========================
    # FOREST ZONES
    # =========================

    "forest_crossroads": ["herb_bundle"],
    "forest_trail": ["torch"],
    "deep_forest": ["pebble"],
    "cave_mouth": ["old_ring"],
    "cave_depths": ["arcane_relic", "silver_ore"],
    "underground_river": ["pebble"],

    # =========================
    # LAKE REGION
    # =========================

    "lakeshore": ["herb_bundle"],
    "lake_island": ["arcane_relic"],
    "spider_grove": ["pebble"],
    "logging_camp": ["big_stick"],

    # =========================
    # EASTERN ROAD / WATCHTOWER
    # =========================

    "eastern_road": ["pebble", "stale_bread"],
    "eastern_logging_yard": ["steel_sword"],
    "watchtower": ["pebble"],

    # =========================
    # GARRISON REGION
    # =========================

    "garrison": ["iron_shield"],
    "garrison_tower": ["simple_ring", "pebble"],
    "harvest_fields": ["herb_bundle"],
    "farmstead_shack": ["greater_potion"],

    # =========================
    # SOUTHERN / COASTAL
    # =========================

    "clearwater_shore": ["pebble"],
    "clearwater_island": ["arcane_relic"],
    "bandit_camp": ["steel_sword", "minor_potion"],

    # =========================
    # VALLEY
    # =========================

    "valley_approach": ["herb_bundle"],
    "hall_path": ["big_book", "short_stick"],
    "hall": ["pebble"],
    "hall_interior": ["stone_ring"],
    "training_grounds": ["iron_shield"],
    "ridge_path": ["herb_bundle"],
    "ridge_mine_entrance": ["pebble"],
    "ridge_mine_tunnels": ["silver_ore", "greater_potion"],
    "ridge_mine_cavern": ["arcane_relic", "silver_ore"],

}

SMITH_IDS = {"blacksmith", "silent_smith", "orin"}

MERCHANT_STOCK = ["home_stone", "stale_bread", "minor_potion", "herb_bundle", "torch", "regen_draught", "elixir_of_guarding", "elixir_of_strength", "greater_potion"]
MERCHANT_LOCATION = "market_square"

WANDERING_MERCHANT_LOCATION = "forge_district"
WANDERING_MERCHANT_POOL = [k for k, v in ITEM_DEFS.items() if v["slot"] in ("weapon", "armor", "misc") and v["gold"] >= 10 and k not in ("dragon_bone_blade", "void_blade")]
WANDERING_STOCK_SIZE = 8
WANDERING_REFRESH_SECONDS = 900  # 15 minutes
_wandering_cache = {"seed": None, "stock": []}

def wandering_stock():
    seed = int(time.time()) // WANDERING_REFRESH_SECONDS
    if _wandering_cache["seed"] != seed:
        rng = random.Random(seed)
        _wandering_cache["stock"] = rng.sample(WANDERING_MERCHANT_POOL, min(WANDERING_STOCK_SIZE, len(WANDERING_MERCHANT_POOL)))
        _wandering_cache["seed"] = seed
    return _wandering_cache["stock"]

# Locks on exits: (from_location, direction) -> {"type": "item"/"quest"/"gold"/"password"}
EXIT_LOCKS = {

    # =========================
    # CITY ENTRY / CONTROL GATES
    # =========================

    ("town_square", "north"): {
        "type": "quest",
        "quest_id": "for_the_children",
        "msg": "There are too many wolves to safely open the gates."
    },
    
    ("flight_roost", "red_bird"): {
        "type": "gold",
        "cost": 3,
        "msg": "A griffin ride costs 3 gold."
    },
    ("flight_roost", "orange_bird"): {
        "type": "gold",
        "cost": 3,
        "msg": "A griffin ride costs 3 gold."
    },
    ("flight_roost", "blue_bird"): {
        "type": "gold",
        "cost": 3,
        "msg": "A griffin ride costs 3 gold."
    },
    ("village_inn", "bird"): {
        "type": "gold",
        "cost": 3,
        "msg": "A griffin ride costs 3 gold."
    },
    ("watchtower", "bird"): {
        "type": "gold",
        "cost": 3,
        "msg": "A griffin ride costs 3 gold."
    },
    ("training_grounds", "bird"): {
        "type": "gold",
        "cost": 3,
        "msg": "A griffin ride costs 3 gold."
    },

    ("cave_mouth", "down"): {
        "type": "item",
        "item": "torch",
        "msg": "The descent requires a light source."
    },
    ("ridge_mine_entrance", "in"): {
        "type": "item",
        "item": "torch",
        "msg": "The descent requires a light source."
    },

    # =========================
    # UNDERCITY / CANALS / SECRET ROUTES
    # =========================

    ("tavern", "down"): {
        "type": "item",
        "item": "old_key",
        "msg": "A loose floor hatch is locked with an old key mechanism."
    },

    ("tavern_cellar", "north"): {
        "type": "password",
        "password": "loose stone",
        "msg": "A heavy stone blocks the passage. Something must be said to move it."
    },

    ("smugglers_passage", "east"): {
        "type": "quest",
        "quest_id": "merchant_ledger",
        "msg": "The vault doors refuse entry until the stolen ledger is recovered."
    },

    # =========================
    # ARCANE DISTRICT
    # =========================

    ("arcane_spire", "in"): {
        "type": "password",
        "password": "suspended",
        "msg": "The sanctum door hums. A single word is etched into the handle. Speak it."
    },


    # =========================
    # MILITARY / ROYAL CONTROL
    # =========================

    ("forge_district", "north"): {
        "type": "quest",
        "quest_id": "soldier_missing",
        "msg": "The royal keep is locked pending missing patrol investigation."
    },

    ("royal_keep", "north"): {
        "type": "quest",
        "quest_id": "captain_missing",
        "msg": "The throne chamber is sealed until the woods are safe."
    },

    # =========================
    # HARBOR / NAVIGATION / TRANSPORT
    # =========================

    ("harbor", "west"): {
        "type": "gold",
        "cost": 12,
        "msg": "A smuggler demands 12 gold for passage to the unmarked vessel."
    },

    ("harbor", "east"): {
        "type": "password",
        "password": "signals",
        "msg": "The lighthouse door is barred. The keeper shouts: What did the dockhand tell you about?"
    },

    # =========================
    # ROAD / REGION PROGRESSION
    # =========================



    # =========================
    # VILLAGE PROGRESSION
    # =========================

    ("village_inn", "up"): {
        "type": "item",
        "item": "old_key",
        "msg": "The upstairs room is locked by the innkeeper."
    },

    ("hall", "in"): {
        "type": "password",
        "password": "food",
        "msg": "The hall gate is sealed by an ancient message. Speak the word of passage."
    },

    # =========================
    # FOREST / WILD ZONES
    # =========================

    ("forest_trail", "east"): {
        "type": "quest",
        "quest_id": "chancellor_watch",
        "msg": "The trail is unsafe until the training grounds have been recaptured."
    },

    # =========================
    # LAKE / RITUAL ZONE
    # =========================



    # =========================
    # EASTERN / WATCHTOWER
    # =========================

    ("eastern_logging_yard", "north"): {
        "type": "gold",
        "cost": 3,
        "msg": "A scout demands 3 gold to pass the watchtower checkpoint."
    },

    # =========================
    # GARRISON
    # =========================

    ("garrison", "west"): {
        "type": "item",
        "item": "command_seal",
        "msg": "Only authorized command seals can access the tower top."
    },

    # =========================
    # MINES / ENDGAME PROGRESSION
    # =========================

    ("ridge_mine_tunnels", "down"): {
        "type": "password",
        "password": "below",
        "msg": "The crack in the floor pulses faintly. The scratched words on the wall seem to be a warning — or an answer."
    },

}

# ── Setup ETC ──

def get_npc_def(location, npc_id):
    for idx, n in enumerate(NPCS.get(location, [])):
        if n["id"] == npc_id:
            return n, idx
    return None, -1

def xp_for_level(level):
    return BASE_XP_TO_LEVEL * level

# ── Database ──

def init_db():
    db = sqlite3.connect(DB_FILE)
    db.executescript("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            location TEXT DEFAULT 'town_square',
            armor TEXT DEFAULT '',
            weapon TEXT DEFAULT '',
            misc TEXT DEFAULT '',
            hp INTEGER DEFAULT 55,
            gold INTEGER DEFAULT 0,
            base_atk INTEGER DEFAULT 2,
            base_def INTEGER DEFAULT 0,
            level INTEGER DEFAULT 1,
            xp INTEGER DEFAULT 0,
            skill_atk INTEGER DEFAULT 0,
            skill_hp INTEGER DEFAULT 0,
            skill_heal INTEGER DEFAULT 0,
            equip_condition INTEGER DEFAULT 50
        );
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER,
            item TEXT,
            FOREIGN KEY(player_id) REFERENCES players(id)
        );
        CREATE TABLE IF NOT EXISTS world_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT,
            item TEXT
        );
        CREATE TABLE IF NOT EXISTS npc_state (
            id TEXT,
            location TEXT,
            npc_idx INTEGER,
            hp INTEGER,
            respawn_at REAL DEFAULT 0,
            PRIMARY KEY (id, location, npc_idx)
        );
        CREATE TABLE IF NOT EXISTS player_quests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER,
            quest_id TEXT,
            status TEXT DEFAULT 'active',
            progress INTEGER DEFAULT 0,
            FOREIGN KEY(player_id) REFERENCES players(id)
        );
        CREATE TABLE IF NOT EXISTS player_verses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER,
            branch TEXT,
            verse_idx INTEGER,
            FOREIGN KEY(player_id) REFERENCES players(id)
        );
        CREATE TABLE IF NOT EXISTS verse_stats (
            username TEXT,
            branch TEXT,
            verse_idx INTEGER,
            correct INTEGER DEFAULT 0,
            incorrect INTEGER DEFAULT 0,
            last_seen REAL DEFAULT 0,
            PRIMARY KEY (username, branch, verse_idx)
        );
    """)
    # migrate: add skill tree columns if missing
    cols = [r[1] for r in db.execute("PRAGMA table_info(players)").fetchall()]
    for col in ("skill_atk", "skill_hp", "skill_heal"):
        if col not in cols:
            db.execute(f"ALTER TABLE players ADD COLUMN {col} INTEGER DEFAULT 0")
    if "equip_condition" not in cols:
        db.execute("ALTER TABLE players ADD COLUMN equip_condition INTEGER DEFAULT 50")
    db.commit()
    # seed npcs if table is empty
    if db.execute("SELECT COUNT(*) FROM npc_state").fetchone()[0] == 0:
        for loc, npcs in NPCS.items():
            for idx, n in enumerate(npcs):
                db.execute("INSERT INTO npc_state (id, location, npc_idx, hp) VALUES (?, ?, ?, ?)", (n["id"], loc, idx, n["hp"]))
    # seed world items if table is empty
    if db.execute("SELECT COUNT(*) FROM world_items").fetchone()[0] == 0:
        for loc, items in DEFAULT_ITEMS.items():
            for item in items:
                db.execute("INSERT INTO world_items (location, item) VALUES (?, ?)", (loc, item))
    db.commit()
    db.close()

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def db_conn():
    return sqlite3.connect(DB_FILE)

# ── Server ──

clients = {}  # username -> socket
clients_lock = threading.Lock()
atk_broadcast_times = {}  # (attacker, target) -> last_broadcast_time
ATK_BROADCAST_COOLDOWN = 10
pending_verse_challenge = {}  # username -> {"npc_id", "loc", "npc_idx", "answers", "ndef"}
pending_quest_offers = {}  # username -> npc_id
pending_password = {}  # username -> (from_loc, direction)
player_buffs = {}  # username -> [{"type", "value", "remaining", "tick_every", "tick_counter"}]
player_cooldowns = {}  # username -> expiry timestamp
npc_taunt = {}  # npc_id -> (username, remaining_commands)
player_parties = {}  # username -> set of usernames (shared object)
pending_party_invites = {}  # username -> inviter


def send_to(sock, msg):
    try:
        sock.sendall((msg + "\n").encode())
    except Exception as e:
        print(f"[SEND ERROR] {e}")

_sock_buffers = {}

def recv_line(sock):
    buf = _sock_buffers.get(sock, "")
    while "\n" not in buf:
        data = sock.recv(4096)
        if not data:
            _sock_buffers.pop(sock, None)
            return None
        buf += data.decode()
    line, rest = buf.split("\n", 1)
    _sock_buffers[sock] = rest
    return line.strip()

def broadcast_to_location(location, msg, exclude=None):
    with clients_lock:
        for uname, sock in clients.items():
            if uname == exclude:
                continue
            db = db_conn()
            row = db.execute("SELECT location FROM players WHERE username=?", (uname,)).fetchone()
            db.close()
            if row and row[0] == location:
                send_to(sock, msg)

def authenticate(sock, addr):
    print(f"[AUTH] Sending welcome to {addr}")
    send_to(sock, "Welcome to the Terminal MMO!")
    send_to(sock, "Type 'login' or 'register':")
    print(f"[AUTH] Welcome sent, waiting for choice")
    while True:
        try:
            choice = recv_line(sock)
            if choice is None:
                return None
            choice = choice.lower()
        except Exception as e:
            print(f"[AUTH ERROR] recv choice: {e}")
            return None
        if choice in ("login", "register"):
            break
        send_to(sock, "Please type 'login' or 'register':")

    send_to(sock, "Username:")
    try:
        username = recv_line(sock)
        if username is None:
            return None
    except Exception as e:
        print(f"[AUTH ERROR] recv username: {e}")
        return None
    send_to(sock, "Password:")
    try:
        password = recv_line(sock)
        if password is None:
            return None
    except Exception as e:
        print(f"[AUTH ERROR] recv password: {e}")
        return None

    db = db_conn()
    if choice == "register":
        if db.execute("SELECT id FROM players WHERE username=?", (username,)).fetchone():
            db.close()
            send_to(sock, "Username already taken. Disconnecting.")
            return None
        db.execute("INSERT INTO players (username, password_hash) VALUES (?, ?)", (username, hash_pw(password)))
        db.commit()
        db.close()
        send_to(sock, f"Account created! Welcome, {username}.")
        return username
    else:
        row = db.execute("SELECT password_hash FROM players WHERE username=?", (username,)).fetchone()
        db.close()
        if not row or row[0] != hash_pw(password):
            send_to(sock, "Invalid credentials. Disconnecting.")
            return None
        send_to(sock, f"Welcome back, {username}!")
        return username

def get_player(db, username):
    return db.execute("SELECT id, location, armor, weapon, misc, hp, base_atk, base_def, level, xp, gold, skill_atk, skill_hp, skill_heal, equip_condition FROM players WHERE username=?", (username,)).fetchone()

def player_slots(row):
    return {"armor": row[2], "weapon": row[3], "misc": row[4]}

def display_name(db, username):
    row = db.execute("SELECT level FROM players WHERE username=?", (username,)).fetchone()
    return f"{username} (Lvl {row[0]})" if row else username

def get_buff_total(username, buff_type):
    return sum(b["value"] for b in player_buffs.get(username, []) if b["type"] == buff_type and b["remaining"] > 0)

def equip_def_total(row):
    return sum(ITEM_DEFS.get(s, {}).get("def", 0) for s in [row[2], row[3], row[4]] if s)

def equip_max_condition(row):
    return 50 + equip_def_total(row)

def degrade_condition(username, db):
    db.execute("UPDATE players SET equip_condition=MAX(0, equip_condition-1) WHERE username=?", (username,))
    db.commit()
    r = db.execute("SELECT equip_condition FROM players WHERE username=?", (username,)).fetchone()
    if r and r[0] == 0:
        return ">> WARNING: Equipment broken! DEF=0, ATK halved. Find a blacksmith to repair!"
    return None

def player_atk(row, username=None):
    total = row[6] + row[8] + row[11]
    for s in [row[2], row[3], row[4]]:
        if s:
            total += ITEM_DEFS.get(s, {}).get("atk", 0)
    if username:
        total += get_buff_total(username, "atk_buff")
    if row[14] <= 0:
        total = total // 2
    return total

def player_def(row, username=None):
    total = row[7] + row[8]
    for s in [row[2], row[3], row[4]]:
        if s:
            total += ITEM_DEFS.get(s, {}).get("def", 0)
    if username:
        total += get_buff_total(username, "def_buff")
    if row[14] <= 0:
        return 0
    return total

def tick_player_buffs(username):
    buffs = player_buffs.get(username, [])
    if not buffs:
        return []
    msgs = []
    expired = []
    for b in buffs:
        b["remaining"] -= 1
        if b["type"] == "hot":
            b["tick_counter"] -= 1
            if b["tick_counter"] <= 0 and b["remaining"] >= 0:
                b["tick_counter"] = b["tick_every"]
                try:
                    db = db_conn()
                    prow = get_player(db, username)
                    if prow and prow[5] > 0:
                        mhp = player_max_hp(prow)
                        if prow[5] < mhp:
                            new_hp = min(mhp, prow[5] + b["value"])
                            db.execute("UPDATE players SET hp=? WHERE id=?", (new_hp, prow[0]))
                            db.commit()
                            msgs.append(f"[HoT] +{b['value']} HP ({new_hp}/{mhp})")
                    db.close()
                except Exception:
                    pass
        elif b["type"] == "poison":
            try:
                db = db_conn()
                prow = get_player(db, username)
                if prow and prow[5] > 0:
                    new_hp = max(0, prow[5] - b["value"])
                    db.execute("UPDATE players SET hp=? WHERE id=?", (new_hp, prow[0]))
                    db.commit()
                    msgs.append(f"[Poison] -{b['value']} HP ({new_hp}/{player_max_hp(prow)})")
                    if new_hp <= 0:
                        msgs.append(player_death(username, db))
                db.close()
            except Exception:
                pass
        if b["remaining"] <= 0:
            expired.append(b)
    for b in expired:
        buffs.remove(b)
        label = {"atk_buff": "ATK", "def_buff": "DEF", "hot": "Regen", "poison": "Poison"}.get(b["type"], b["type"])
        msgs.append(f"[Expired] {label} wore off.")
    if not buffs:
        player_buffs.pop(username, None)
    return msgs

def grant_xp(username, db, amount):
    prow = get_player(db, username)
    pid, level, xp = prow[0], prow[8], prow[9]
    xp += amount
    msgs = [f"You gained {amount} XP."]
    old_level = level
    while xp >= xp_for_level(level):
        xp -= xp_for_level(level)
        level += 1
        msgs.append(f"*** LEVEL UP! You are now level {level}! (+1 skill point — type 'skilltree') ***")
    db.execute("UPDATE players SET level=?, xp=? WHERE id=?", (level, xp, pid))
    db.commit()
    if level > old_level:
        prow2 = get_player(db, username)
        db.execute("UPDATE players SET hp=? WHERE id=?", (player_max_hp(prow2), pid))
        db.commit()
        loc = prow2[1]
        broadcast_to_location(loc, f">> {username} reached level {level}!", exclude=username)
    return msgs

def advance_kill_quests(username, db, npc_id):
    pid = get_player(db, username)[0]
    for npc, q in QUESTS.items():
        if q["type"] != "kill" or not npc_id.startswith(q["target"]):
            continue
        row = db.execute("SELECT id, progress FROM player_quests WHERE player_id=? AND quest_id=? AND status='active'", (pid, q["quest_id"])).fetchone()
        if row:
            db.execute("UPDATE player_quests SET progress=? WHERE id=?", (row[1] + 1, row[0]))
            db.commit()

def advance_location_quests(username, db, location):
    pid = get_player(db, username)[0]
    for npc, q in QUESTS.items():
        if q["type"] != "location" or q["target"] != location:
            continue
        row = db.execute("SELECT id, progress FROM player_quests WHERE player_id=? AND quest_id=? AND status='active'", (pid, q["quest_id"])).fetchone()
        if row and row[1] < q["count"]:
            db.execute("UPDATE player_quests SET progress=? WHERE id=?", (q["count"], row[0]))
            db.commit()

def calc_damage(atk, dfn):
    return max(1, atk - dfn)

def npc_difficulty(ndef):
    return max(1, (ndef["hp"] + ndef["atk"] + ndef["def"]) // 10)

import re

def strip_punct(w):
    return re.sub(r'[^a-zA-Z0-9]', '', w).lower()

def record_verse_stat(username, branch, idx, correct):
    db = db_conn()
    col = "correct" if correct else "incorrect"
    db.execute(f"""INSERT INTO verse_stats (username, branch, verse_idx, {col}, last_seen)
        VALUES (?, ?, ?, 1, ?)
        ON CONFLICT(username, branch, verse_idx)
        DO UPDATE SET {col}={col}+1, last_seen=?""",
        (username, branch, idx, time.time(), time.time()))
    db.commit()
    db.close()

def pick_weighted_verse(username, all_verses_with_keys):
    db = db_conn()
    now = time.time()
    weighted = []
    for branch, idx, ref, text in all_verses_with_keys:
        row = db.execute("SELECT correct, incorrect, last_seen FROM verse_stats WHERE username=? AND branch=? AND verse_idx=?",
            (username, branch, idx)).fetchone()
        if not row:
            weight = 10.0  # never seen = high priority
        else:
            c, ic, ls = row
            total = c + ic
            accuracy = c / total if total > 0 else 0
            staleness = min((now - ls) / 86400, 7)  # days since last seen, cap 7
            weight = (1 - accuracy) * 5 + staleness + 0.5
        weighted.append((weight, branch, idx, ref, text))
    db.close()
    total_w = sum(w[0] for w in weighted)
    r = random.random() * total_w
    cumulative = 0
    for w, branch, idx, ref, text in weighted:
        cumulative += w
        if r <= cumulative:
            return branch, idx, ref, text
    return weighted[-1][1:]

def make_verse_challenge(username, difficulty=None):
    db = db_conn()
    pid = get_player(db, username)[0]
    rows = db.execute("SELECT branch, verse_idx FROM player_verses WHERE player_id=?", (pid,)).fetchall()
    db.close()
    all_keyed = []
    for branch, idx in rows:
        v_list = VERSES.get(branch, [])
        if idx < len(v_list):
            all_keyed.append((branch, idx, v_list[idx][0], v_list[idx][1]))
    if not all_keyed:
        for cat_name, cat_list in VERSES.items():
            if cat_list:
                all_keyed.append((cat_name, 0, cat_list[0][0], cat_list[0][1]))
        if not all_keyed:
            return "...", ["???"], "...", None, None, 1
    v_branch, v_idx, ref, text = pick_weighted_verse(username, all_keyed)
    if difficulty is None:
        db2 = db_conn()
        row = db2.execute("SELECT correct, incorrect FROM verse_stats WHERE username=? AND branch=? AND verse_idx=?", (username, v_branch, v_idx)).fetchone()
        db2.close()
        if not row or (row[0] + row[1]) == 0:
            difficulty = 1
        else:
            acc = row[0] / (row[0] + row[1])
            difficulty = max(1, min(10, int(acc * 10) + 1))
    if random.random() < 0.25:
        words = ref.split()
        n_blanks = min(difficulty, max(1, len(words) - 1))
        indices = random.sample(range(len(words)), n_blanks)
        answers = [strip_punct(words[i]) for i in sorted(indices)]
        display = list(words)
        for i in indices:
            display[i] = "___"
        return f"{text}\nReference: {' '.join(display)}", answers, f"[{ref}] {text}", v_branch, v_idx, difficulty
    words = text.split()
    n_blanks = min(difficulty, max(1, len(words) - 1))
    indices = random.sample(range(len(words)), n_blanks)
    answers = [strip_punct(words[i]) for i in sorted(indices)]
    display = list(words)
    for i in indices:
        display[i] = "___"
    return f"[{ref}] {' '.join(display)}", answers, f"[{ref}] {text}", v_branch, v_idx, difficulty

def npc_alive(db, npc_id, location, npc_idx=0):
    r = db.execute("SELECT hp, respawn_at FROM npc_state WHERE id=? AND location=? AND npc_idx=?", (npc_id, location, npc_idx)).fetchone()
    if not r:
        return False
    if r[0] <= 0 and time.time() >= r[1]:
        ndef = None
        for loc, npcs in NPCS.items():
            for n in npcs:
                if n["id"] == npc_id:
                    ndef = n
                    break
        if ndef:
            db.execute("UPDATE npc_state SET hp=?, respawn_at=0 WHERE id=? AND location=? AND npc_idx=?", (ndef["hp"], npc_id, location, npc_idx))
            db.commit()
        return True
    return r[0] > 0

def hostile_counter_attack(username, db, loc):
    msgs = []
    prow = get_player(db, username)
    if prow[5] <= 0:
        return msgs
    for _nidx, n in enumerate(NPCS.get(loc, [])):
        if not n["hostile"]:
            continue
        if not npc_alive(db, n["id"], loc, _nidx):
            continue
        taunt = npc_taunt.get(n["id"])
        if taunt and taunt[1] > 0:
            taunter = taunt[0]
            if taunter != username:
                trow = get_player(db, taunter)
                if trow and trow[1] == loc:
                    continue
                npc_taunt.pop(n["id"])
        p_def = player_def(prow, username)
        ab = n.get("armor_break", 0)
        effective_def = max(0, p_def - ab)
        dmg = calc_damage(n["atk"], effective_def)
        new_hp = max(0, prow[5] - dmg)
        db.execute("UPDATE players SET hp=? WHERE id=?", (new_hp, prow[0]))
        db.commit()
        cond_warn = degrade_condition(username, db)
        ab_tag = f" [armor break -{ab} DEF]" if ab else ""
        msgs.append(f"{n['name']} attacks you for {dmg} damage!{ab_tag} (HP: {new_hp}/{player_max_hp(prow)})")
        if cond_warn:
            msgs.append(cond_warn)
        ls = n.get("lifesteal", 0)
        if ls and dmg > 0:
            heal_amt = max(1, int(dmg * ls))
            npc_hp_row = db.execute("SELECT hp FROM npc_state WHERE id=? AND location=? AND npc_idx=?", (n["id"], loc, _nidx)).fetchone()
            if npc_hp_row:
                new_npc_hp = min(n["hp"], npc_hp_row[0] + heal_amt)
                db.execute("UPDATE npc_state SET hp=? WHERE id=? AND location=? AND npc_idx=?", (new_npc_hp, n["id"], loc, _nidx))
                db.commit()
                msgs.append(f"{n['name']} drains {heal_amt} HP from you!")
        psn = n.get("poison")
        if psn:
            already = any(b["type"] == "poison" for b in player_buffs.get(username, []))
            if not already:
                player_buffs.setdefault(username, []).append({"type": "poison", "value": psn["dmg"], "remaining": psn["duration"], "tick_every": 1, "tick_counter": 1})
                msgs.append(f"{n['name']} poisons you! ({psn['dmg']} dmg for {psn['duration']} commands)")
        if new_hp <= 0:
            msgs.append(player_death(username, db))
            break
        prow = get_player(db, username)
    return msgs

def player_max_hp(row):
    return PLAYER_MAX_HP + row[8] * 5 + row[12] * 5  # +5 HP per level, +5 per skill_hp point

def player_death(username, db):
    for nid, t in list(npc_taunt.items()):
        if t[0] == username:
            npc_taunt.pop(nid)
    prow = get_player(db, username)
    gold_lost = prow[10] // 4
    new_cond = prow[14] // 2
    db.execute("UPDATE players SET hp=?, location='town_square', gold=gold-?, equip_condition=? WHERE id=?", (player_max_hp(prow), gold_lost, new_cond, prow[0]))
    db.commit()
    dname = display_name(db, username)
    broadcast_to_location(prow[1], f">> {dname} has been slain!", exclude=username)
    broadcast_to_location("town_square", f">> {dname} respawned.", exclude=username)
    msg = "You died! Respawning in Town Square..."
    if gold_lost > 0:
        msg += f" You lost {gold_lost} gold."
    return msg

def cmd_look(username):
    db = db_conn()
    row = get_player(db, username)
    pid, loc = row[0], row[1]
    info = LOCATIONS[loc]
    lines = [f"\n=== {info['name']} ===", info["desc"], ""]

    exit_labels = []
    for d in info["exits"]:
        lock = EXIT_LOCKS.get((loc, d))
        if lock:
            if lock["type"] == "item":
                exit_labels.append(f"{d} [needs {lock['item']}]")
            elif lock["type"] == "quest":
                exit_labels.append(f"{d} [quest locked]")
            elif lock["type"] == "gold":
                exit_labels.append(f"{d} [{lock['cost']}g toll]")
            elif lock["type"] == "password":
                exit_labels.append(f"{d} [password]")
        else:
            exit_labels.append(d)
    lines.append(f"Exits: {', '.join(exit_labels)}")

    items = [r[0] for r in db.execute("SELECT item FROM world_items WHERE location=?", (loc,)).fetchall()]
    if items:
        item_strs = []
        for i in items:
            if i.startswith("gold_"):
                amt = i.split('_',1)[1]
                item_strs.append(f"{amt} gold ({i})")
                continue
            d = ITEM_DEFS.get(i, {})
            parts = [i]
            if d.get("atk"): parts.append(f"ATK+{d['atk']}")
            if d.get("def"): parts.append(f"DEF+{d['def']}")
            if d.get("gold"): parts.append(f"{d['gold']}g")
            item_strs.append(" ".join(parts))
        lines.append(f"Items here: {', '.join(item_strs)}")

    npcs_here = []
    for _nidx, n in enumerate(NPCS.get(loc, [])):
        if npc_alive(db, n["id"], loc, _nidx):
            hp = db.execute("SELECT hp FROM npc_state WHERE id=? AND location=? AND npc_idx=?", (n["id"], loc, _nidx)).fetchone()[0]
            tag = " [hostile]" if n["hostile"] else ""
            traits = []
            if n.get("lifesteal"): traits.append("lifesteal")
            if n.get("armor_break"): traits.append("armor-break")
            if n.get("poison"): traits.append("poison")
            if traits: tag += " [" + ",".join(traits) + "]"
            npcs_here.append(f"{n['name']} ({n['id']}){tag} HP:{hp}/{n['hp']} Difficulty:{npc_difficulty(n)}")
    if npcs_here:
        lines.append("NPCs:")
        for npc_str in npcs_here:
            lines.append(f"  {npc_str}")

    others = []
    with clients_lock:
        for uname in clients:
            if uname == username:
                continue
            pr = get_player(db, uname)
            if pr and pr[1] == loc:
                others.append(f"{display_name(db, uname)} HP:{pr[5]}/{player_max_hp(pr)} ATK:{player_atk(pr, uname)} DEF:{player_def(pr, uname)}")
    db.close()
    if others:
        lines.append("Players here:")
        for o in others:
            lines.append(f"  {o}")
    return "\n".join(lines)

def cmd_go(username, direction):
    db = db_conn()
    row = get_player(db, username)
    pid, loc = row[0], row[1]
    exits = LOCATIONS[loc]["exits"]
    if direction not in exits:
        db.close()
        return f"There is no exit '{direction}'. Exits: {', '.join(exits.keys())}"
    new_loc = exits[direction]
    lock = EXIT_LOCKS.get((loc, direction))
    if lock:
        if lock["type"] == "item":
            has = row[2] == lock["item"] or row[3] == lock["item"] or row[4] == lock["item"] or db.execute("SELECT id FROM inventory WHERE player_id=? AND item=?", (pid, lock["item"])).fetchone()
            if not has:
                db.close()
                return lock["msg"]
        elif lock["type"] == "quest":
            done = db.execute("SELECT id FROM player_quests WHERE player_id=? AND quest_id=? AND status='complete'", (pid, lock["quest_id"])).fetchone()
            if not done:
                db.close()
                return lock["msg"]
        elif lock["type"] == "gold":
            if row[10] < lock["cost"]:
                db.close()
                return f"{lock['msg']} (You have {row[10]}g)"
            db.execute("UPDATE players SET gold=gold-? WHERE id=?", (lock["cost"], pid))
            db.commit()
        elif lock["type"] == "password":
            pending_password[username] = (loc, direction)
            db.close()
            return lock["msg"]
    db.execute("UPDATE players SET location=? WHERE id=?", (new_loc, pid))
    db.commit()
    for nid, t in list(npc_taunt.items()):
        if t[0] == username:
            npc_taunt.pop(nid)
    db.close()
    db2 = db_conn()
    dname = display_name(db2, username)
    db2.close()
    broadcast_to_location(loc, f">> {dname} left to the {direction}.", exclude=username)
    broadcast_to_location(new_loc, f">> {dname} arrived.", exclude=username)
    db3 = db_conn()
    advance_location_quests(username, db3, new_loc)
    db3.close()
    return cmd_look(username)

def cmd_take(username, item_name):
    db = db_conn()
    row = get_player(db, username)
    pid, loc = row[0], row[1]
    # pick up gold pile
    if item_name.startswith("gold_"):
        wrow = db.execute("SELECT id, item FROM world_items WHERE location=? AND item=?", (loc, item_name)).fetchone()
        if wrow:
            amt = int(wrow[1].split("_", 1)[1])
            db.execute("DELETE FROM world_items WHERE id=?", (wrow[0],))
            db.execute("UPDATE players SET gold=gold+? WHERE id=?", (amt, pid))
            db.commit()
            db.close()
            db2 = db_conn()
            broadcast_to_location(loc, f">> {display_name(db2, username)} picked up {amt} gold.", exclude=username)
            db2.close()
            return f"You picked up {amt} gold."
    row = db.execute("SELECT id FROM world_items WHERE location=? AND item=?", (loc, item_name)).fetchone()
    if not row:
        db.close()
        return f"There is no '{item_name}' here."
    db.execute("DELETE FROM world_items WHERE id=?", (row[0],))
    db.execute("INSERT INTO inventory (player_id, item) VALUES (?, ?)", (pid, item_name))
    db.commit()
    db.close()
    db2 = db_conn()
    broadcast_to_location(loc, f">> {display_name(db2, username)} picked up {item_name}.", exclude=username)
    db2.close()
    return f"You picked up {item_name}."

def cmd_drop(username, item_name):
    db = db_conn()
    prow = get_player(db, username)
    pid, loc, slots = prow[0], prow[1], player_slots(prow)
    # drop gold
    try:
        amt = int(item_name)
        if amt < 1 or prow[10] < amt:
            db.close()
            return f"You don't have enough gold. (You have {prow[10]}g)"
        db.execute("UPDATE players SET gold=gold-? WHERE id=?", (amt, pid))
        db.execute("INSERT INTO world_items (location, item) VALUES (?, ?)", (loc, f"gold_{amt}"))
        db.commit()
        dname = display_name(db, username)
        db.close()
        broadcast_to_location(loc, f">> {dname} dropped {amt} gold.", exclude=username)
        return f"You dropped {amt} gold."
    except ValueError:
        pass
    for s, v in slots.items():
        if v == item_name:
            db.execute(f"UPDATE players SET {s}='' WHERE id=?", (pid,))
            db.execute("INSERT INTO world_items (location, item) VALUES (?, ?)", (loc, item_name))
            db.commit()
            dname = display_name(db, username)
            db.close()
            broadcast_to_location(loc, f">> {dname} dropped {item_name}.", exclude=username)
            return f"You unequipped and dropped {item_name}."
    row = db.execute("SELECT id FROM inventory WHERE player_id=? AND item=?", (pid, item_name)).fetchone()
    if not row:
        db.close()
        return f"You don't have '{item_name}'."
    db.execute("DELETE FROM inventory WHERE id=?", (row[0],))
    db.execute("INSERT INTO world_items (location, item) VALUES (?, ?)", (loc, item_name))
    db.commit()
    dname = display_name(db, username)
    db.close()
    broadcast_to_location(loc, f">> {dname} dropped {item_name}.", exclude=username)
    return f"You dropped {item_name}."

def cmd_equip(username, item_name):
    db = db_conn()
    prow = get_player(db, username)
    pid, slots = prow[0], player_slots(prow)
    idef = ITEM_DEFS.get(item_name)
    if not idef or idef["slot"] == "backpack":
        db.close()
        return f"You can't equip '{item_name}'."
    slot = idef["slot"]
    row = db.execute("SELECT id FROM inventory WHERE player_id=? AND item=?", (pid, item_name)).fetchone()
    if not row:
        db.close()
        return f"You don't have '{item_name}'."
    if slots[slot]:
        db.execute("INSERT INTO inventory (player_id, item) VALUES (?, ?)", (pid, slots[slot]))
    db.execute("DELETE FROM inventory WHERE id=?", (row[0],))
    db.execute(f"UPDATE players SET {slot}=? WHERE id=?", (item_name, pid))
    db.commit()
    new_row = get_player(db, username)
    mc = equip_max_condition(new_row)
    if new_row[14] > mc:
        db.execute("UPDATE players SET equip_condition=? WHERE id=?", (mc, pid))
        db.commit()
    db.close()
    return f"You equipped {item_name} ({slot})."

def cmd_unequip(username, slot_name):
    if slot_name not in EQUIP_SLOTS:
        return f"Invalid slot. Slots: {', '.join(EQUIP_SLOTS)}"
    db = db_conn()
    prow = get_player(db, username)
    pid, slots = prow[0], player_slots(prow)
    if not slots[slot_name]:
        db.close()
        return f"Nothing equipped in {slot_name}."
    item = slots[slot_name]
    db.execute(f"UPDATE players SET {slot_name}='' WHERE id=?", (pid,))
    db.execute("INSERT INTO inventory (player_id, item) VALUES (?, ?)", (pid, item))
    db.commit()
    new_row = get_player(db, username)
    mc = equip_max_condition(new_row)
    if new_row[14] > mc:
        db.execute("UPDATE players SET equip_condition=? WHERE id=?", (mc, pid))
        db.commit()
    db.close()
    return f"You unequipped {item} from {slot_name}."

def item_skill_tag(name):
    d = ITEM_DEFS.get(name, {})
    if d.get("wtype") == "heal": return f" (heal - {d.get('heal', 0)})"
    if d.get("wtype") == "crit": return f" (crit - x3)"
    if d.get("taunt"): return f" (taunt - {d['taunt']})"
    return ""

def cmd_inventory(username):
    db = db_conn()
    prow = get_player(db, username)
    pid, slots = prow[0], player_slots(prow)
    items = [r[0] for r in db.execute("SELECT item FROM inventory WHERE player_id=?", (pid,)).fetchall()]
    db.close()
    gold = prow[10]
    cond = f"{prow[14]}/{equip_max_condition(prow)}"
    lines = [f"Gold: {gold}  Condition: {cond}", "Equipment:"]
    for s in EQUIP_SLOTS:
        v = (slots[s] + item_skill_tag(slots[s])) if slots[s] else "(empty)"
        lines.append(f"  {s}: {v}")
    lines.append("Backpack:")
    if items:
        for item in items:
            lines.append(f"  {item}{item_skill_tag(item)}")
    else:
        lines.append("  (empty)")
    return "\n".join(lines)

def npc_kill_rewards(username, db, ndef, loc, pid, _nidx):
    npc_taunt.pop(ndef["id"], None)
    lines = [f"{ndef['name']} has been slain!"]
    db.execute("UPDATE npc_state SET hp=0, respawn_at=? WHERE id=? AND location=? AND npc_idx=?", (time.time() + NPC_RESPAWN_DELAY, ndef["id"], loc, _nidx))
    db.commit()
    dropped = [loot for loot in ndef["loot"] if random.random() < 0.25]
    for loot in dropped:
        db.execute("INSERT INTO world_items (location, item) VALUES (?, ?)", (loc, loot))
    db.commit()
    if dropped:
        lines.append(f"Loot dropped: {', '.join(dropped)}")
    gold_drop = ndef["hp"] // 2
    if gold_drop > 0:
        db.execute("UPDATE players SET gold=gold+? WHERE id=?", (gold_drop, pid))
        db.commit()
        lines.append(f"You looted {gold_drop} gold.")
    xp_amt = ndef["hp"]
    lines += grant_xp(username, db, xp_amt)
    advance_kill_quests(username, db, ndef["id"])
    party = player_parties.get(username)
    if party:
        with clients_lock:
            for uname in party:
                if uname == username:
                    continue
                if uname not in clients:
                    continue
                pr = get_player(db, uname)
                if pr and pr[1] == loc and pr[5] > 0:
                    xp_msgs = grant_xp(uname, db, xp_amt)
                    advance_kill_quests(uname, db, ndef["id"])
                    send_to(clients[uname], f">> {ndef['name']} was slain! " + " ".join(xp_msgs))
    return lines

def handle_verse_answer(username, answer):
    ch = pending_verse_challenge.pop(username, None)
    if not ch:
        return None
    db = db_conn()
    prow = get_player(db, username)
    loc = prow[1]
    if loc != ch["loc"]:
        db.close()
        return "You moved away from the fight."
    given = [strip_punct(w) for w in answer.split()]
    expected = ch["answers"]
    # Study challenge
    if ch.get("study"):
        if given == expected:
            if ch.get("v_branch") is not None:
                record_verse_stat(username, ch["v_branch"], ch["v_idx"], True)
            sxp = min(ch.get("study_diff", 5), 10)
            xp_msgs = grant_xp(username, db, sxp)
            db.close()
            return f"Correct! (+{sxp} XP) " + " ".join(xp_msgs) + f"\n  Verse: {ch.get('verse_hint', '')}"
        if ch.get("v_branch") is not None:
            record_verse_stat(username, ch["v_branch"], ch["v_idx"], False)
        db.close()
        return f"Not quite. Expected: {' '.join(expected)}\n  Verse: {ch.get('verse_hint', '')}"
    # Heal challenge
    if ch.get("skill_type") == "heal":
        cd = ch.get("cooldown", 1)
        if cd > 0:
            player_cooldowns[username] = time.time() + cd
        if given == expected:
            target = ch["heal_target"]
            trow = get_player(db, target)
            if not trow or trow[1] != loc:
                db.close()
                return f"Correct! But {target} is no longer here."
            heal_amt = ch["heal_amt"]
            mhp = player_max_hp(trow)
            new_hp = min(mhp, trow[5] + heal_amt)
            actual = new_hp - trow[5]
            db.execute("UPDATE players SET hp=? WHERE id=?", (new_hp, trow[0]))
            db.commit()
            with clients_lock:
                if target in clients:
                    send_to(clients[target], f">> {display_name(db, username)} heals you for {actual} HP! (HP: {new_hp}/{mhp})")
            broadcast_to_location(loc, f">> {display_name(db, username)} heals {display_name(db, target)} for {actual} HP!", exclude=username)
            db.close()
            if ch.get("v_branch") is not None:
                record_verse_stat(username, ch["v_branch"], ch["v_idx"], True)
            return f"Correct! You heal {target} for {actual} HP! (Their HP: {new_hp}/{mhp})"
        else:
            db.close()
            if ch.get("v_branch") is not None:
                record_verse_stat(username, ch["v_branch"], ch["v_idx"], False)
            return f"Wrong! Expected: {' '.join(expected)}\n  Verse: {ch.get('verse_hint', '')}\nHeal failed."
    # Taunt challenge
    if ch.get("skill_type") == "taunt":
        cd = ch.get("cooldown", 1)
        if cd > 0:
            player_cooldowns[username] = time.time() + cd
        if given == expected:
            npc_taunt[ch["npc_id"]] = (username, ch["taunt_dur"])
            broadcast_to_location(loc, f">> {display_name(db, username)} taunted {ch['ndef']['name']} for {ch['taunt_dur']} cmds!", exclude=username)
            db.close()
            if ch.get("v_branch") is not None:
                record_verse_stat(username, ch["v_branch"], ch["v_idx"], True)
            return f"Correct! Taunted {ch['ndef']['name']} for {ch['taunt_dur']} commands!"
        else:
            db.close()
            if ch.get("v_branch") is not None:
                record_verse_stat(username, ch["v_branch"], ch["v_idx"], False)
            return f"Wrong! Expected: {' '.join(expected)}\n  Verse: {ch.get('verse_hint', '')}\nTaunt failed."
    # PvP challenge
    if "pvp_target" in ch:
        target = ch["pvp_target"]
        trow = get_player(db, target)
        if not trow or trow[1] != loc or trow[5] <= 0:
            db.close()
            return f"{target} is no longer here."
        if given == expected:
            if ch.get("v_branch") is not None:
                record_verse_stat(username, ch["v_branch"], ch["v_idx"], True)
            dmg = ch["crit_dmg"]
            new_hp = max(0, trow[5] - dmg)
            db.execute("UPDATE players SET hp=? WHERE id=?", (new_hp, trow[0]))
            db.commit()
            cond_warn = degrade_condition(target, db)
            tag = "CRITICAL HIT! " if ch.get("crit") else ""
            lines = [f"{tag}Correct! You strike {target} for {dmg} damage! (Their HP: {new_hp}/{player_max_hp(trow)})"]
            with clients_lock:
                if target in clients:
                    hit_msg = f">> {display_name(db, username)} hits you for {dmg} damage! (HP: {new_hp}/{player_max_hp(trow)})"
                    if cond_warn:
                        hit_msg += "\n" + cond_warn
                    send_to(clients[target], hit_msg)
            if new_hp <= 0:
                lines.append(f"{target} has been slain!")
                death_msg = player_death(target, db)
                with clients_lock:
                    if target in clients:
                        send_to(clients[target], death_msg)
            cd = ch.get("cooldown", 1)
            if cd > 0 and not ch.get("crit"):
                player_cooldowns[username] = time.time() + cd
                lines.append(f"(Weapon cooldown: {cd}s)")
            db.close()
            return "\n".join(lines)
        else:
            if ch.get("v_branch") is not None:
                record_verse_stat(username, ch["v_branch"], ch["v_idx"], False)
            p_atk_val = player_atk(trow, target)
            p_def_val = player_def(prow, username)
            retaliate = calc_damage(p_atk_val, p_def_val) * 2
            new_php = max(0, prow[5] - retaliate)
            db.execute("UPDATE players SET hp=? WHERE id=?", (new_php, prow[0]))
            db.commit()
            cond_warn = degrade_condition(username, db)
            lines = [f"Wrong! Expected: {' '.join(expected)}", f"  Verse: {ch.get('verse_hint', '')}"]
            if cond_warn:
                lines.append(cond_warn)
            lines.append(f"{target} retaliates for {retaliate} damage! (HP: {new_php}/{player_max_hp(prow)})")
            with clients_lock:
                if target in clients:
                    send_to(clients[target], f">> {display_name(db, username)} failed an attack on you!")
            if new_php <= 0:
                lines.append(player_death(username, db))
            db.close()
            return "\n".join(lines)
    # NPC challenge
    if not npc_alive(db, ch["npc_id"], ch["loc"], ch["npc_idx"]):
        db.close()
        return f"{ch['ndef']['name']} is already dead."
    if given == expected:
        if ch.get("v_branch") is not None:
            record_verse_stat(username, ch["v_branch"], ch["v_idx"], True)
        npc_hp = db.execute("SELECT hp FROM npc_state WHERE id=? AND location=? AND npc_idx=?", (ch["npc_id"], ch["loc"], ch["npc_idx"])).fetchone()[0]
        hit = ch.get("crit_dmg", 1)
        new_hp = max(0, npc_hp - hit)
        tag = "CRITICAL HIT! " if ch.get("crit") else ""
        lines = [f"{tag}Correct! {ch['ndef']['name']} takes {hit} damage! (HP: {new_hp}/{ch['ndef']['hp']})"]
        taunt = npc_taunt.get(ch["npc_id"])
        if taunt:
            rem = taunt[1] - 1
            if rem <= 0:
                npc_taunt.pop(ch["npc_id"])
            else:
                npc_taunt[ch["npc_id"]] = (taunt[0], rem)
        if new_hp <= 0:
            lines += npc_kill_rewards(username, db, ch["ndef"], loc, prow[0], ch["npc_idx"])
        else:
            db.execute("UPDATE npc_state SET hp=? WHERE id=? AND location=? AND npc_idx=?", (new_hp, ch["npc_id"], ch["loc"], ch["npc_idx"]))
            db.commit()
            if not ch["ndef"]["hostile"]:
                prow = get_player(db, username)
                taunt = npc_taunt.get(ch["npc_id"])
                if taunt and taunt[1] > 0 and taunt[0] != username:
                    lines.append(f"{ch['ndef']['name']} is focused on {taunt[0]}!")
                else:
                    ab = ch["ndef"].get("armor_break", 0)
                    eff_def = max(0, player_def(prow, username) - ab)
                    n_dmg = calc_damage(ch["ndef"]["atk"], eff_def)
                    new_php = max(0, prow[5] - n_dmg)
                    db.execute("UPDATE players SET hp=? WHERE id=?", (new_php, prow[0]))
                    db.commit()
                    cond_warn = degrade_condition(username, db)
                    ab_tag = f" [armor break -{ab} DEF]" if ab else ""
                    lines.append(f"{ch['ndef']['name']} strikes back for {n_dmg} damage!{ab_tag} (HP: {new_php}/{player_max_hp(prow)})")
                    if cond_warn:
                        lines.append(cond_warn)
                    ls = ch["ndef"].get("lifesteal", 0)
                    if ls and n_dmg > 0:
                        heal_amt = max(1, int(n_dmg * ls))
                        npc_hp_row = db.execute("SELECT hp FROM npc_state WHERE id=? AND location=? AND npc_idx=?", (ch["npc_id"], ch["loc"], ch["npc_idx"])).fetchone()
                        if npc_hp_row:
                            new_npc_hp = min(ch["ndef"]["hp"], npc_hp_row[0] + heal_amt)
                            db.execute("UPDATE npc_state SET hp=? WHERE id=? AND location=? AND npc_idx=?", (new_npc_hp, ch["npc_id"], ch["loc"], ch["npc_idx"]))
                            db.commit()
                            lines.append(f"{ch['ndef']['name']} drains {heal_amt} HP from you!")
                    psn = ch["ndef"].get("poison")
                    if psn and not any(b["type"] == "poison" for b in player_buffs.get(username, [])):
                        player_buffs.setdefault(username, []).append({"type": "poison", "value": psn["dmg"], "remaining": psn["duration"], "tick_every": 1, "tick_counter": 1})
                        lines.append(f"{ch['ndef']['name']} poisons you! ({psn['dmg']} dmg for {psn['duration']} commands)")
                    if new_php <= 0:
                        lines.append(player_death(username, db))
        db.close()
        return "\n".join(lines)
    else:
        if ch.get("v_branch") is not None:
            record_verse_stat(username, ch["v_branch"], ch["v_idx"], False)
        ab = ch["ndef"].get("armor_break", 0)
        eff_def = max(0, player_def(prow, username) - ab)
        crit_dmg = max(1, ch["ndef"]["atk"] * 2 - eff_def)
        new_php = max(0, prow[5] - crit_dmg)
        db.execute("UPDATE players SET hp=? WHERE id=?", (new_php, prow[0]))
        db.commit()
        cond_warn = degrade_condition(username, db)
        ab_tag = f" [armor break -{ab} DEF]" if ab else ""
        lines = [f"Wrong! Expected: {' '.join(expected)}", f"  Verse: {ch.get('verse_hint', '')}"]
        if cond_warn:
            lines.append(cond_warn)
        lines.append(f"{ch['ndef']['name']} strikes you for {crit_dmg} damage!{ab_tag} (HP: {new_php}/{player_max_hp(prow)})")
        ls = ch["ndef"].get("lifesteal", 0)
        if ls and crit_dmg > 0:
            heal_amt = max(1, int(crit_dmg * ls))
            npc_hp_row = db.execute("SELECT hp FROM npc_state WHERE id=? AND location=? AND npc_idx=?", (ch["npc_id"], ch["loc"], ch["npc_idx"])).fetchone()
            if npc_hp_row:
                new_npc_hp = min(ch["ndef"]["hp"], npc_hp_row[0] + heal_amt)
                db.execute("UPDATE npc_state SET hp=? WHERE id=? AND location=? AND npc_idx=?", (new_npc_hp, ch["npc_id"], ch["loc"], ch["npc_idx"]))
                db.commit()
                lines.append(f"{ch['ndef']['name']} drains {heal_amt} HP from you!")
        psn = ch["ndef"].get("poison")
        if psn and not any(b["type"] == "poison" for b in player_buffs.get(username, [])):
            player_buffs.setdefault(username, []).append({"type": "poison", "value": psn["dmg"], "remaining": psn["duration"], "tick_every": 1, "tick_counter": 1})
            lines.append(f"{ch['ndef']['name']} poisons you! ({psn['dmg']} dmg for {psn['duration']} commands)")
        if new_php <= 0:
            lines.append(player_death(username, db))
        db.close()
        return "\n".join(lines)

def cmd_attack(username, target):
    db = db_conn()
    prow = get_player(db, username)
    pid, loc = prow[0], prow[1]
    held = prow[3]
    held_def = ITEM_DEFS.get(held, {}) if held else {}
    cooldown = held_def.get("cooldown", 1)
    p_atk = player_atk(prow, username)
    # try NPC — verse challenge
    ndef, _nidx = get_npc_def(loc, target)
    if ndef and npc_alive(db, ndef["id"], loc, _nidx):
        challenge_text, answers, verse_hint, v_branch, v_idx, _ = make_verse_challenge(username)
        pending_verse_challenge[username] = {"npc_id": ndef["id"], "loc": loc, "npc_idx": _nidx, "answers": answers, "ndef": ndef, "crit_dmg": p_atk, "verse_hint": verse_hint, "v_branch": v_branch, "v_idx": v_idx}
        key = (username, ndef["id"])
        now = time.time()
        npc_hp = db.execute("SELECT hp FROM npc_state WHERE id=? AND location=? AND npc_idx=?", (ndef["id"], loc, _nidx)).fetchone()[0]
        if now - atk_broadcast_times.get(key, 0) >= ATK_BROADCAST_COOLDOWN:
            atk_broadcast_times[key] = now
            broadcast_to_location(loc, f">> {display_name(db, username)} is fighting {ndef['name']}!", exclude=username)
        db.close()
        return f"You challenge {ndef['name']}! (HP: {npc_hp}/{ndef['hp']})\nFill in the blanks:\n{challenge_text}\nType the missing words in order, separated by spaces:"
    # try player — verse challenge
    with clients_lock:
        target_online = target in clients
    if target_online:
        trow = get_player(db, target)
        if trow and trow[1] == loc and trow[5] > 0:
            t_def = player_def(trow, target)
            dmg = calc_damage(p_atk, t_def)
            challenge_text, answers, verse_hint, v_branch, v_idx, _ = make_verse_challenge(username)
            pending_verse_challenge[username] = {"pvp_target": target, "loc": loc, "answers": answers, "crit_dmg": dmg, "cooldown": cooldown, "verse_hint": verse_hint, "v_branch": v_branch, "v_idx": v_idx}
            key = (username, target)
            now = time.time()
            if now - atk_broadcast_times.get(key, 0) >= ATK_BROADCAST_COOLDOWN:
                atk_broadcast_times[key] = now
                broadcast_to_location(loc, f">> {display_name(db, username)} is fighting {display_name(db, target)}!", exclude=username)
            db.close()
            return f"You challenge {target}! \nFill in the blanks:\n{challenge_text}\nType the missing words in order, separated by spaces:"
    db.close()
    return f"No valid target '{target}' here."

def cmd_skill(username, arg):
    parts = arg.split(None, 1)
    if len(parts) < 2:
        return "Usage: skill <slot> <target>"
    slot, target = parts[0], parts[1]
    if slot not in EQUIP_SLOTS:
        return f"Invalid slot. Slots: {', '.join(EQUIP_SLOTS)}"
    db = db_conn()
    prow = get_player(db, username)
    pid, loc = prow[0], prow[1]
    slots = player_slots(prow)
    item = slots.get(slot)
    if not item:
        db.close()
        return f"Nothing equipped in {slot}."
    idef = ITEM_DEFS.get(item, {})
    cooldown = idef.get("cooldown", 1)
    # heal skill
    if idef.get("wtype") == "heal":
        with clients_lock:
            target_online = target in clients
        if not target_online:
            db.close()
            return f"Player '{target}' not found here."
        trow = get_player(db, target)
        if not trow or trow[1] != loc:
            db.close()
            return f"Player '{target}' not found here."
        heal_amt = idef.get("heal", 0) + prow[13] * 3
        challenge_text, answers, verse_hint, v_branch, v_idx, _ = make_verse_challenge(username)
        pending_verse_challenge[username] = {"skill_type": "heal", "loc": loc, "answers": answers, "heal_target": target, "heal_amt": heal_amt, "cooldown": cooldown, "verse_hint": verse_hint, "v_branch": v_branch, "v_idx": v_idx}
        db.close()
        return f"Healing {target}! \nFill in the blanks:\n{challenge_text}\nType the missing words in order, separated by spaces:"
    # crit skill
    if idef.get("wtype") == "crit":
        crit_cd = idef.get("skill_cd", 10)
        crit_dmg = idef.get("atk", 0) * 3
        # try NPC — verse challenge with crit damage
        ndef, _nidx = get_npc_def(loc, target)
        if ndef and npc_alive(db, ndef["id"], loc, _nidx):
            challenge_text, answers, verse_hint, v_branch, v_idx, _ = make_verse_challenge(username)
            pending_verse_challenge[username] = {"npc_id": ndef["id"], "loc": loc, "npc_idx": _nidx, "answers": answers, "ndef": ndef, "crit": True, "crit_dmg": crit_dmg, "verse_hint": verse_hint, "v_branch": v_branch, "v_idx": v_idx}
            player_cooldowns[username] = time.time() + crit_cd
            npc_hp = db.execute("SELECT hp FROM npc_state WHERE id=? AND location=? AND npc_idx=?", (ndef["id"], loc, _nidx)).fetchone()[0]
            broadcast_to_location(loc, f">> {display_name(db, username)} prepares a CRITICAL STRIKE on {ndef['name']}!", exclude=username)
            db.close()
            return f"CRITICAL STRIKE on {ndef['name']}! (HP: {npc_hp}/{ndef['hp']}, Skill CD: {crit_cd}s)\nFill in the blanks:\n{challenge_text}\nType the missing words in order, separated by spaces:"
        # try player — verse challenge with crit damage
        with clients_lock:
            target_online = target in clients
        if target_online:
            trow = get_player(db, target)
            if trow and trow[1] == loc and trow[5] > 0:
                challenge_text, answers, verse_hint, v_branch, v_idx, _ = make_verse_challenge(username)
                pending_verse_challenge[username] = {"pvp_target": target, "loc": loc, "answers": answers, "crit": True, "crit_dmg": crit_dmg, "cooldown": crit_cd, "verse_hint": verse_hint, "v_branch": v_branch, "v_idx": v_idx}
                player_cooldowns[username] = time.time() + crit_cd
                broadcast_to_location(loc, f">> {display_name(db, username)} prepares a CRITICAL STRIKE on {display_name(db, target)}!", exclude=username)
                db.close()
                return f"CRITICAL STRIKE on {target}! (Skill CD: {crit_cd}s)\nFill in the blanks:\n{challenge_text}\nType the missing words in order, separated by spaces:"
        db.close()
        return f"No valid target '{target}' here."
    # taunt skill
    if idef.get("taunt"):
        ndef, _nidx = get_npc_def(loc, target)
        if not ndef or not npc_alive(db, ndef["id"], loc, _nidx):
            db.close()
            return f"No living NPC '{target}' here."
        dur = idef["taunt"]
        challenge_text, answers, verse_hint, v_branch, v_idx, _ = make_verse_challenge(username)
        pending_verse_challenge[username] = {"skill_type": "taunt", "loc": loc, "answers": answers, "npc_id": ndef["id"], "ndef": ndef, "taunt_dur": dur, "cooldown": cooldown, "verse_hint": verse_hint, "v_branch": v_branch, "v_idx": v_idx}
        db.close()
        return f"Taunting {ndef['name']}! \nFill in the blanks:\n{challenge_text}\nType the missing words in order, separated by spaces:"
    db.close()
    return f"No skill on {item} in {slot} slot."

def cmd_talk(username, npc_id):
    db = db_conn()
    prow = get_player(db, username)
    pid, loc = prow[0], prow[1]
    ndef, _nidx = get_npc_def(loc, npc_id)
    if not ndef or not npc_alive(db, ndef["id"], loc, _nidx):
        db.close()
        return f"There is no '{npc_id}' here to talk to."
    quest = QUESTS.get(npc_id)
    if not quest:
        db.close()
        msg = f"{ndef['name']}: \"{ndef['dialogue']}\""
        if npc_id == "merchant":
            stock = "\n".join(f"  {i} - {ITEM_DEFS[i]['gold']*2}g" for i in MERCHANT_STOCK)
            msg += f"\nStock:\n{stock}"
        elif npc_id == "wandering_merchant":
            ws = wandering_stock()
            stock = "\n".join(f"  {i} - {ITEM_DEFS[i]['gold']*3}g" for i in ws)
            remaining = WANDERING_REFRESH_SECONDS - (int(time.time()) % WANDERING_REFRESH_SECONDS)
            msg += f"\nStock (refreshes in {remaining//60}m {remaining%60}s):\n{stock}"
        return msg
    done = db.execute("SELECT id FROM player_quests WHERE player_id=? AND quest_id=? AND status='complete'", (pid, quest["quest_id"])).fetchone()
    if done:
        db.close()
        return f"{ndef['name']}: \"Thanks again for your help!\""
    active = db.execute("SELECT progress FROM player_quests WHERE player_id=? AND quest_id=? AND status='active'", (pid, quest["quest_id"])).fetchone()
    if active:
        prog = active[0]
        needed = quest["count"]
        if quest["type"] == "item":
            prog = min(db.execute("SELECT COUNT(*) FROM inventory WHERE player_id=? AND item=?", (pid, quest["target"])).fetchone()[0], needed)
        if prog >= needed:
            db.execute("UPDATE player_quests SET status='complete', progress=? WHERE player_id=? AND quest_id=? AND status='active'", (needed, pid, quest["quest_id"]))
            db.commit()
            if quest["type"] == "item":
                irow = db.execute("SELECT id FROM inventory WHERE player_id=? AND item=?", (pid, quest["target"])).fetchone()
                if irow:
                    db.execute("DELETE FROM inventory WHERE id=?", (irow[0],))
                    db.commit()
            lines = [f"{ndef['name']}: \"Well done! Quest complete!\""]
            lines += grant_xp(username, db, quest["xp_reward"])
            if quest.get("gold_reward", 0) > 0:
                db.execute("UPDATE players SET gold=gold+? WHERE id=?", (quest["gold_reward"], pid))
                db.commit()
                lines.append(f"Received: {quest['gold_reward']} gold.")
            if quest.get("item_reward"):
                db.execute("INSERT INTO inventory (player_id, item) VALUES (?, ?)", (pid, quest["item_reward"]))
                db.commit()
                lines.append(f"Received: {quest['item_reward']}")
            db.close()
            return "\n".join(lines)
        db.close()
        return f"{ndef['name']}: \"How's the quest going?\"\n  [{quest['name']}] Progress: {prog}/{needed}"
    db.close()
    reward_str = f"{quest['xp_reward']} XP"
    if quest.get("gold_reward", 0) > 0:
        reward_str += f" + {quest['gold_reward']}g"
    if quest.get("item_reward"):
        reward_str += f" + {quest['item_reward']}"
    pending_quest_offers[username] = npc_id
    return f"{ndef['name']}: \"{quest['desc']}\"\n  Quest: {quest['name']}\n  Reward: {reward_str}\n  Type 'yes' to accept."

def cmd_accept_quest(username):
    npc_id = pending_quest_offers.pop(username, None)
    if not npc_id:
        return "No quest to accept."
    quest = QUESTS.get(npc_id)
    if not quest:
        return "No quest to accept."
    db = db_conn()
    pid = get_player(db, username)[0]
    if db.execute("SELECT id FROM player_quests WHERE player_id=? AND quest_id=?", (pid, quest["quest_id"])).fetchone():
        db.close()
        return "You already have or completed this quest."
    db.execute("INSERT INTO player_quests (player_id, quest_id) VALUES (?, ?)", (pid, quest["quest_id"]))
    db.commit()
    db.close()
    return f"Quest accepted: {quest['name']}"

def cmd_quests(username):
    db = db_conn()
    pid = get_player(db, username)[0]
    rows = db.execute("SELECT quest_id, progress FROM player_quests WHERE player_id=? AND status='active'", (pid,)).fetchall()
    db.close()
    if not rows:
        return "No active quests."
    lines = ["Active Quests:"]
    for quest_id, prog in rows:
        for npc, q in QUESTS.items():
            if q["quest_id"] == quest_id:
                lines.append(f"  {q['name']} - {q['desc']} ({prog}/{q['count']})")
                break
    return "\n".join(lines)

def cmd_use(username, item_name):
    db = db_conn()
    prow = get_player(db, username)
    pid = prow[0]
    idef = ITEM_DEFS.get(item_name)
    if not idef or "use" not in idef:
        db.close()
        return f"You can't use '{item_name}'."
    row = db.execute("SELECT id FROM inventory WHERE player_id=? AND item=?", (pid, item_name)).fetchone()
    if not row:
        db.close()
        return f"You don't have '{item_name}'."
    db.execute("DELETE FROM inventory WHERE id=?", (row[0],))
    db.commit()
    eff = idef["use"]
    lines = [f"You consume {item_name}."]
    if eff["type"] == "heal":
        mhp = player_max_hp(prow)
        new_hp = min(mhp, prow[5] + eff["value"])
        db.execute("UPDATE players SET hp=? WHERE id=?", (new_hp, pid))
        db.commit()
        lines.append(f"Restored {new_hp - prow[5]} HP. (HP: {new_hp}/{mhp})")
    elif eff["type"] == "hot":
        buff = {"type": "hot", "value": eff["value"], "remaining": eff["duration"], "tick_every": eff["tick"], "tick_counter": eff["tick"]}
        player_buffs.setdefault(username, []).append(buff)
        lines.append(f"Regenerating {eff['value']} HP every {eff['tick']} cmd(s) for {eff['duration']} commands.")
    elif eff["type"] in ("atk_buff", "def_buff"):
        buff = {"type": eff["type"], "value": eff["value"], "remaining": eff["duration"]}
        player_buffs.setdefault(username, []).append(buff)
        label = "ATK" if eff["type"] == "atk_buff" else "DEF"
        lines.append(f"+{eff['value']} {label} for {eff['duration']} commands.")
    elif eff["type"] == "teleport":
        dest = eff["target"]
        old_loc = prow[1]
        db.execute("UPDATE players SET location=? WHERE id=?", (dest, pid))
        db.commit()
        dname = display_name(db, username)
        db.close()
        broadcast_to_location(old_loc, f">> {dname} vanished.", exclude=username)
        broadcast_to_location(dest, f">> {dname} appeared.", exclude=username)
        return lines[0] + "\n" + cmd_look(username)
    db.close()
    return "\n".join(lines)

def cmd_repair(username):
    db = db_conn()
    prow = get_player(db, username)
    loc = prow[1]
    has_smith = any(n["id"] in SMITH_IDS and npc_alive(db, n["id"], loc, i) for i, n in enumerate(NPCS.get(loc, [])))
    if not has_smith:
        db.close()
        return "There is no blacksmith here."
    max_cond = equip_max_condition(prow)
    if prow[14] >= max_cond:
        db.close()
        return f"Equipment already at full condition ({prow[14]}/{max_cond})."
    cost = 0
    for s in [prow[2], prow[3], prow[4]]:
        if s:
            cost += ITEM_DEFS.get(s, {}).get("gold", 0)
    cost = max(1, cost * 10 // 100)
    if prow[10] < cost:
        db.close()
        return f"Not enough gold. Repair costs {cost}g. (You have {prow[10]}g)"
    db.execute("UPDATE players SET equip_condition=?, gold=gold-? WHERE id=?", (max_cond, cost, prow[0]))
    db.commit()
    db.close()
    return f"Equipment repaired to {max_cond}/{max_cond}. (-{cost}g)"

def cmd_stats(username):
    db = db_conn()
    prow = get_player(db, username)
    db.close()
    sp_avail = prow[8] - 1 - (prow[11] + prow[12] + prow[13])
    cond = f"{prow[14]}/{equip_max_condition(prow)}"
    return f"{username} - Lvl: {prow[8]}  XP: {prow[9]}/{xp_for_level(prow[8])}  HP: {prow[5]}/{player_max_hp(prow)}  ATK: {player_atk(prow, username)}  DEF: {player_def(prow, username)}  Gold: {prow[10]}  SP: {sp_avail}  Cond: {cond}"

def format_item_stats(name):
    d = ITEM_DEFS.get(name)
    if not d:
        return f"{name} - No info available."
    lines = [f"=== {name} ===", f"  Slot: {d['slot']}"]
    if d.get("atk"): lines.append(f"  ATK: +{d['atk']}")
    if d.get("def"): lines.append(f"  DEF: +{d['def']}")
    if d.get("gold"): lines.append(f"  Value: {d['gold']}g")
    if d.get("cooldown"): lines.append(f"  Cooldown: {d['cooldown']}s")
    if d.get("taunt"): lines.append(f"  Skill: Taunt {d['taunt']} cmds")
    if d.get("wtype") == "heal": lines.append(f"  Skill: Heal {d.get('heal', 0)} HP")
    if d.get("wtype") == "crit": lines.append(f"  Skill: Crit x3 ({d.get('atk',0)*3} dmg, {d.get('skill_cd',0)}s cd)")
    if d.get("use"):
        u = d["use"]
        if u["type"] == "heal": lines.append(f"  Use: Heals {u['value']} HP")
        elif u["type"] == "hot": lines.append(f"  Use: Regen {u['value']} HP every {u['tick']} cmd(s) for {u['duration']} cmds")
        elif u["type"] == "atk_buff": lines.append(f"  Use: +{u['value']} ATK for {u['duration']} cmds")
        elif u["type"] == "def_buff": lines.append(f"  Use: +{u['value']} DEF for {u['duration']} cmds")
    return "\n".join(lines)

def cmd_inspect(username, target):
    db = db_conn()
    prow = get_player(db, username)
    pid, loc = prow[0], prow[1]
    target_lower = target.lower()
    # check item: inventory, equipped, or ground
    if target_lower in ITEM_DEFS:
        slots = player_slots(prow)
        has = any(v == target_lower for v in slots.values())
        if not has:
            has = db.execute("SELECT id FROM inventory WHERE player_id=? AND item=?", (pid, target_lower)).fetchone()
        if not has:
            has = db.execute("SELECT id FROM world_items WHERE location=? AND item=?", (loc, target_lower)).fetchone()
        db.close()
        if has:
            return format_item_stats(target_lower)
        return f"No '{target_lower}' in your possession or nearby."
    # check player
    trow = get_player(db, target)
    if trow and trow[1] == loc:
        lines = [f"=== {display_name(db, target)} ==="]
        lines.append(f"  HP: {trow[5]}/{player_max_hp(trow)}  ATK: {player_atk(trow, target)}  DEF: {player_def(trow, target)}")
        lines.append(f"  Armor: {trow[2] or '(empty)'}")
        lines.append(f"  Weapon: {trow[3] or '(empty)'}")
        lines.append(f"  Misc: {trow[4] or '(empty)'}")
        db.close()
        return "\n".join(lines)
    db.close()
    return f"Nothing named '{target}' found here."

def cmd_sell(username, item_name):
    db = db_conn()
    prow = get_player(db, username)
    pid, loc = prow[0], prow[1]
    at_merchant = loc == MERCHANT_LOCATION and npc_alive(db, "merchant", loc, 0)
    at_wandering = loc == WANDERING_MERCHANT_LOCATION and npc_alive(db, "wandering_merchant", loc, 0)
    if not at_merchant and not at_wandering:
        db.close()
        return "There is no merchant here."
    idef = ITEM_DEFS.get(item_name)
    if not idef:
        db.close()
        return f"Unknown item '{item_name}'."
    value = idef["gold"]
    slots = player_slots(prow)
    for s, v in slots.items():
        if v == item_name:
            db.execute(f"UPDATE players SET {s}='', gold=gold+? WHERE id=?", (value, pid))
            db.commit()
            db.close()
            return f"Sold {item_name} (unequipped) for {value} gold."
    row = db.execute("SELECT id FROM inventory WHERE player_id=? AND item=?", (pid, item_name)).fetchone()
    if not row:
        db.close()
        return f"You don't have '{item_name}'."
    db.execute("DELETE FROM inventory WHERE id=?", (row[0],))
    db.execute("UPDATE players SET gold=gold+? WHERE id=?", (value, pid))
    db.commit()
    db.close()
    return f"Sold {item_name} for {value} gold."

def cmd_buy(username, item_name):
    db = db_conn()
    prow = get_player(db, username)
    pid, loc = prow[0], prow[1]
    at_merchant = loc == MERCHANT_LOCATION and npc_alive(db, "merchant", loc, 0)
    at_wandering = loc == WANDERING_MERCHANT_LOCATION and npc_alive(db, "wandering_merchant", loc, 0)
    if not at_merchant and not at_wandering:
        db.close()
        return "There is no merchant here."
    if at_wandering and item_name in wandering_stock():
        cost = ITEM_DEFS[item_name]["gold"] * 3
        if prow[10] < cost:
            db.close()
            return f"{item_name} costs {cost} gold. You have {prow[10]}."
        db.execute("UPDATE players SET gold=gold-? WHERE id=?", (cost, pid))
        db.execute("INSERT INTO inventory (player_id, item) VALUES (?, ?)", (pid, item_name))
        db.commit()
        db.close()
        return f"Bought {item_name} for {cost} gold."
    if at_merchant and item_name in MERCHANT_STOCK:
        cost = ITEM_DEFS[item_name]["gold"] * 2
        if prow[10] < cost:
            db.close()
            return f"{item_name} costs {cost} gold. You have {prow[10]}."
        db.execute("UPDATE players SET gold=gold-? WHERE id=?", (cost, pid))
        db.execute("INSERT INTO inventory (player_id, item) VALUES (?, ?)", (pid, item_name))
        db.commit()
        db.close()
        return f"Bought {item_name} for {cost} gold."
    db.close()
    if at_wandering:
        ws = wandering_stock()
        items = ", ".join(f"{i} ({ITEM_DEFS[i]['gold']*3}g)" for i in ws)
        return f"Not in stock. Current wares: {items}"
    items = ", ".join(f"{i} ({ITEM_DEFS[i]['gold']*2}g)" for i in MERCHANT_STOCK)
    return f"Not for sale. Stock: {items}"

def cmd_say(username, message):
    db = db_conn()
    row = get_player(db, username)
    loc = row[1]
    db.close()
    db2 = db_conn()
    broadcast_to_location(loc, f"{display_name(db2, username)} says: {message}", exclude=username)
    db2.close()
    return f"You say: {message}"

def cmd_skilltree(username, arg):
    db = db_conn()
    prow = get_player(db, username)
    pid = prow[0]
    s_atk, s_hp, s_heal = prow[11], prow[12], prow[13]
    total_spent = s_atk + s_hp + s_heal
    total_points = prow[8] - 1
    avail = total_points - total_spent
    if not arg:
        lines = ["=== Skill Tree ===",
                 f"  Points available: {avail}/{total_points}",
                 f"  attack  [{s_atk}] — +{s_atk} ATK",
                 f"  health  [{s_hp}] — +{s_hp * 5} Max HP",
                 f"  healing [{s_heal}] — +{s_heal * 3} Heal Power",
                 "Usage: skilltree <branch> <points> | skilltree reset"]
        db.close()
        return "\n".join(lines)
    if arg.strip() == "reset":
        db.execute("UPDATE players SET skill_atk=0, skill_hp=0, skill_heal=0 WHERE id=?", (pid,))
        db.execute("DELETE FROM player_verses WHERE player_id=?", (pid,))
        db.execute("DELETE FROM verse_stats WHERE username=?", (db.execute("SELECT username FROM players WHERE id=?", (pid,)).fetchone()[0],))
        # clamp HP to new max
        prow2 = get_player(db, db.execute("SELECT username FROM players WHERE id=?", (pid,)).fetchone()[0])
        mhp = player_max_hp(prow2)
        if prow2[5] > mhp:
            db.execute("UPDATE players SET hp=? WHERE id=?", (mhp, pid))
        db.commit()
        db.close()
        return "Skill points reset. All points refunded."
    parts = arg.split()
    if len(parts) != 2:
        db.close()
        return "Usage: skilltree <branch> <points> | skilltree reset"
    branch, amt_str = parts
    if branch not in ("attack", "health", "healing"):
        db.close()
        return "Branches: attack, health, healing"
    try:
        amt = int(amt_str)
    except ValueError:
        db.close()
        return "Points must be a number."
    if amt < 1 or amt > avail:
        db.close()
        return f"You have {avail} points available."
    col = {"attack": "skill_atk", "health": "skill_hp", "healing": "skill_heal"}[branch]
    old_val = {"attack": s_atk, "health": s_hp, "healing": s_heal}[branch]
    db.execute(f"UPDATE players SET {col}={col}+? WHERE id=?", (amt, pid))
    db.commit()
    verse_msgs = []
    branch_verses = VERSES.get(branch, [])
    for i in range(old_val * 3, (old_val + amt) * 3):
        if i < len(branch_verses):
            existing = db.execute("SELECT id FROM player_verses WHERE player_id=? AND branch=? AND verse_idx=?", (pid, branch, i)).fetchone()
            if not existing:
                db.execute("INSERT INTO player_verses (player_id, branch, verse_idx) VALUES (?, ?, ?)", (pid, branch, i))
                ref, text = branch_verses[i]
                verse_msgs.append(f"  New verse unlocked! [{ref}]")
    db.commit()
    db.close()
    result = f"Invested {amt} point(s) in {branch}."
    if verse_msgs:
        result += "\n" + "\n".join(verse_msgs)
    return result

def cmd_verses(username):
    db = db_conn()
    prow = get_player(db, username)
    pid = prow[0]
    rows = db.execute("SELECT branch, verse_idx FROM player_verses WHERE player_id=? ORDER BY branch, verse_idx", (pid,)).fetchall()
    db.close()
    if not rows:
        return "No verses unlocked yet. Allocate skill points to unlock verses."
    lines = ["=== Verses ==="]
    for branch, idx in rows:
        v_list = VERSES.get(branch, [])
        if idx < len(v_list):
            ref, text = v_list[idx]
            lines.append(f"  [{branch.title()}] {ref}")
    return "\n".join(lines)

def cmd_study(username, arg=""):
    diff = None
    if arg.strip().isdigit():
        diff = max(1, int(arg.strip()))
    challenge_text, answers, verse_hint, v_branch, v_idx, diff = make_verse_challenge(username, diff)
    db = db_conn()
    prow = get_player(db, username)
    db.close()
    pending_verse_challenge[username] = {"study": True, "loc": prow[1], "answers": answers, "verse_hint": verse_hint, "v_branch": v_branch, "v_idx": v_idx, "study_diff": diff}
    return f"=== Study (difficulty {diff}) ===\nFill in the blank:\n{challenge_text}\nType the missing word(s):"

def cmd_party(username, arg):
    parts = arg.split() if arg else []
    if not parts:
        party = player_parties.get(username)
        if not party:
            return "Not in a party. Usage: party invite <player> | party accept | party leave"
        db = db_conn()
        members = [f"  {display_name(db, m)}" for m in party]
        db.close()
        return "Party members:\n" + "\n".join(members)
    sub = parts[0]
    if sub == "invite":
        if len(parts) < 2:
            return "Usage: party invite <player>"
        target = parts[1].lower()
        if target == username:
            return "You can't invite yourself."
        with clients_lock:
            if target not in clients:
                return f"Player '{target}' is not online."
        db = db_conn()
        prow = get_player(db, username)
        trow = get_player(db, target)
        db.close()
        if not trow or trow[1] != prow[1]:
            return f"Player '{target}' is not in your location."
        my_party = player_parties.get(username)
        their_party = player_parties.get(target)
        if their_party:
            return f"{target} is already in a party."
        if my_party and len(my_party) >= 5:
            return "Party is full (max 5)."
        pending_party_invites[target] = username
        with clients_lock:
            if target in clients:
                send_to(clients[target], f">> {username} invited you to a party. Type 'party accept' to join.")
        return f"Invited {target} to your party."
    if sub == "accept":
        inviter = pending_party_invites.pop(username, None)
        if not inviter:
            return "No pending party invite."
        if player_parties.get(username):
            return "You're already in a party. Leave first."
        party = player_parties.get(inviter)
        if not party:
            party = {inviter}
            player_parties[inviter] = party
        if len(party) >= 5:
            return "That party is full."
        party.add(username)
        player_parties[username] = party
        with clients_lock:
            for m in party:
                if m != username and m in clients:
                    send_to(clients[m], f">> {username} joined the party!")
        return f"You joined {inviter}'s party!"
    if sub == "leave":
        party = player_parties.pop(username, None)
        if not party:
            return "You're not in a party."
        party.discard(username)
        with clients_lock:
            for m in list(party):
                if m in clients:
                    send_to(clients[m], f">> {username} left the party.")
        if len(party) == 1:
            last = next(iter(party))
            player_parties.pop(last, None)
            with clients_lock:
                if last in clients:
                    send_to(clients[last], ">> Party disbanded.")  
        return "You left the party."
    return "Usage: party invite <player> | party accept | party leave"

def cmd_help():
    return """
Commands:
  look              - Examine your surroundings
  go <direction>    - Move (north, south, east, west, up, down)
  take <item>       - Pick up an item
  drop <item/amount> - Drop an item or gold
  equip <item>      - Equip an item to its slot
  unequip <slot>    - Unequip a slot (armor/weapon/misc)
  inventory / inv   - View your inventory
  attack <target>   - Attack an NPC or player
  skill <slot> <tgt> - Use slot's skill (heal/taunt/crit)
  talk <npc>        - Talk to an NPC
  quests            - View active quests
  use <item>        - Consume a usable item
  stats             - View your combat stats
  verses            - View unlocked verses
  study             - Practice verses for XP (no penalty)
  skilltree         - View/allocate skill points
  inspect <target>  - Inspect an item, player, or NPC
  sell <item>       - Sell an item to the merchant
  buy <item>        - Buy an item from the merchant
  repair            - Repair equipment at a blacksmith
  give <player> <amt> - Give gold to a player
  say <message>     - Speak to players in your location
  party             - View/invite/accept/leave party
  who               - List all online players
  macro <fkey> <cmd>  - Set F-key macro (omit cmd to remove)
  macros            - List all macros
  help              - Show this help
  quit              - Disconnect
""".strip()

def cmd_who():
    with clients_lock:
        names = list(clients.keys())
    if not names:
        return "No one is online."
    db = db_conn()
    labeled = [display_name(db, n) for n in names]
    db.close()
    return f"Online ({len(names)}): {', '.join(labeled)}"

def handle_command(username, raw):
    raw = raw.strip()
    if not raw:
        return ""
    if username in pending_verse_challenge:
        result = handle_verse_answer(username, raw)
        if result is not None:
            buff_msgs = tick_player_buffs(username)
            if buff_msgs:
                result = result + "\n" + "\n".join(buff_msgs)
            db = db_conn()
            prow = get_player(db, username)
            counter_msgs = hostile_counter_attack(username, db, prow[1])
            db.close()
            if counter_msgs:
                result = result + "\n" + "\n".join(counter_msgs)
            if prow[14] <= 0:
                result = result + "\n(Your equipment is broken! ATK halved, DEF=0. Use 'repair' at a blacksmith.)"
            return result
    if username in pending_password:
        from_loc, direction = pending_password.pop(username)
        lock = EXIT_LOCKS.get((from_loc, direction))
        if lock and raw.lower() == lock["password"]:
            return cmd_go(username, direction)
        return "Wrong password."
    parts = raw.split(None, 1)
    cmd = parts[0].lower()
    arg = parts[1] if len(parts) > 1 else ""

    # check weapon cooldown for attack/skill commands
    if cmd in ("attack", "skill"):
        cd_until = player_cooldowns.get(username, 0)
        if time.time() < cd_until:
            return f"Weapon on cooldown! ({cd_until - time.time():.1f}s remaining)"

    if cmd == "go":
        if not arg:
            return "Go where? Usage: go <direction>"
        buff_msgs = tick_player_buffs(username)
        db = db_conn()
        prow = get_player(db, username)
        if prow[5] <= 0:
            db.close()
            result = "You are dead."
            if buff_msgs:
                result = "\n".join(buff_msgs) + "\n" + result
            return result
        loc = prow[1]
        blocked = False
        block_msgs = []
        for _nidx, n in enumerate(NPCS.get(loc, [])):
            if not n["hostile"]:
                continue
            if not npc_alive(db, n["id"], loc, _nidx):
                continue
            if random.random() < 0.5:
                p_def = player_def(prow, username)
                ab = n.get("armor_break", 0)
                dmg = calc_damage(n["atk"], max(0, p_def - ab))
                new_hp = max(0, prow[5] - dmg)
                db.execute("UPDATE players SET hp=? WHERE id=?", (new_hp, prow[0]))
                db.commit()
                cond_warn = degrade_condition(username, db)
                block_msgs.append(f"{n['name']} blocks your escape and hits you for {dmg} damage! (HP: {new_hp}/{player_max_hp(prow)})")
                if cond_warn:
                    block_msgs.append(cond_warn)
                if new_hp <= 0:
                    block_msgs.append(player_death(username, db))
                    db.close()
                    result = "\n".join(block_msgs)
                    if buff_msgs:
                        result = "\n".join(buff_msgs) + "\n" + result
                    return result
                prow = get_player(db, username)
                blocked = True
                break
        db.close()
        if blocked:
            result = "\n".join(block_msgs)
            if buff_msgs:
                result = "\n".join(buff_msgs) + "\n" + result
            return result
        result = cmd_go(username, arg.lower())
        if buff_msgs:
            result = "\n".join(buff_msgs) + "\n" + result
        return result

    # all non-go commands trigger hostile counter-attack afterward
    result = None
    if cmd == "look":
        result = cmd_look(username)
    elif cmd == "take":
        if not arg:
            return "Take what? Usage: take <item>"
        result = cmd_take(username, arg.lower())
    elif cmd == "drop":
        if not arg:
            return "Drop what? Usage: drop <item>"
        result = cmd_drop(username, arg.lower())
    elif cmd == "equip":
        if not arg:
            return "Equip what? Usage: equip <item>"
        result = cmd_equip(username, arg.lower())
    elif cmd == "unequip":
        if not arg:
            return f"Unequip which slot? Slots: {', '.join(EQUIP_SLOTS)}"
        result = cmd_unequip(username, arg.lower())
    elif cmd in ("inventory", "inv"):
        result = cmd_inventory(username)
    elif cmd == "attack":
        if not arg:
            return "Attack what? Usage: attack <target>"
        result = cmd_attack(username, arg.lower())
    elif cmd == "skill":
        if not arg:
            return "Usage: skill <slot> <target>"
        result = cmd_skill(username, arg.lower())
    elif cmd == "talk":
        if not arg:
            return "Talk to whom? Usage: talk <npc>"
        result = cmd_talk(username, arg.lower())
    elif cmd == "use":
        if not arg:
            return "Use what? Usage: use <item>"
        result = cmd_use(username, arg.lower())
    elif cmd == "stats":
        result = cmd_stats(username)
    elif cmd == "inspect":
        if not arg:
            return "Inspect whom? Usage: inspect <player>"
        result = cmd_inspect(username, arg)
    elif cmd == "yes":
        result = cmd_accept_quest(username)
    elif cmd == "quests":
        result = cmd_quests(username)
    elif cmd == "sell":
        if not arg:
            return "Sell what? Usage: sell <item>"
        result = cmd_sell(username, arg.lower())
    elif cmd == "buy":
        if not arg:
            return "Buy what? Usage: buy <item>"
        result = cmd_buy(username, arg.lower())
    elif cmd == "give":
        if not arg:
            return "Usage: give <player> <amount>"
        parts = arg.split()
        if len(parts) != 2:
            return "Usage: give <player> <amount>"
        target, amt_str = parts[0].lower(), parts[1]
        try:
            amt = int(amt_str)
        except ValueError:
            return "Amount must be a number."
        if amt < 1:
            return "Amount must be >= 1."
        db = db_conn()
        prow = get_player(db, username)
        if prow[10] < amt:
            db.close()
            return f"You don't have enough gold. (You have {prow[10]}g)"
        trow = db.execute("SELECT id, location FROM players WHERE username=?", (target,)).fetchone()
        if not trow or trow[1] != prow[1]:
            db.close()
            return f"Player '{target}' not found here."
        db.execute("UPDATE players SET gold=gold-? WHERE id=?", (amt, prow[0]))
        db.execute("UPDATE players SET gold=gold+? WHERE id=?", (amt, trow[0]))
        db.commit()
        with clients_lock:
            if target in clients:
                send_to(clients[target], f">> {display_name(db, username)} gave you {amt} gold.")
        db.close()
        result = f"You gave {target} {amt} gold."
    elif cmd == "say":
        if not arg:
            return "Say what? Usage: say <message>"
        result = cmd_say(username, arg)
    elif cmd == "spawn":
        if username.lower() not in ADMINS:
            return f"Unknown command: {cmd}. Type 'help' for commands."
        if not arg:
            return "Usage: spawn <item>"
        item = arg.lower()
        if item not in ITEM_DEFS:
            return f"Unknown item '{item}'."
        db = db_conn()
        pid = get_player(db, username)[0]
        db.execute("INSERT INTO inventory (player_id, item) VALUES (?, ?)", (pid, item))
        db.commit()
        db.close()
        result = f"[ADMIN] Spawned {item}."
    elif cmd == "setlevel":
        if username.lower() not in ADMINS:
            return f"Unknown command: {cmd}. Type 'help' for commands."
        parts = arg.split()
        if len(parts) != 2:
            return "Usage: setlevel <player> <level>"
        tname, lvl_str = parts[0].lower(), parts[1]
        try:
            lvl = int(lvl_str)
        except ValueError:
            return "Level must be a number."
        if lvl < 1:
            return "Level must be >= 1."
        db = db_conn()
        trow = db.execute("SELECT id FROM players WHERE username=?", (tname,)).fetchone()
        if not trow:
            db.close()
            return f"Player '{tname}' not found."
        db.execute("UPDATE players SET level=?, xp=0 WHERE id=?", (lvl, trow[0]))
        prow2 = get_player(db, tname)
        db.execute("UPDATE players SET hp=? WHERE id=?", (player_max_hp(prow2), trow[0]))
        db.commit()
        db.close()
        result = f"[ADMIN] Set {tname} to level {lvl}."
    elif cmd == "setgold":
        if username.lower() not in ADMINS:
            return f"Unknown command: {cmd}. Type 'help' for commands."
        parts = arg.split()
        if len(parts) != 2:
            return "Usage: setgold <player> <amount>"
        tname, gold_str = parts[0].lower(), parts[1]
        try:
            gold = int(gold_str)
        except ValueError:
            return "Gold must be a number."
        if gold < 0:
            return "Gold must be >= 0."
        db = db_conn()
        trow = db.execute("SELECT id FROM players WHERE username=?", (tname,)).fetchone()
        if not trow:
            db.close()
            return f"Player '{tname}' not found."
        db.execute("UPDATE players SET gold=? WHERE id=?", (gold, trow[0]))
        db.commit()
        db.close()
        result = f"[ADMIN] Set {tname} gold to {gold}."
    elif cmd == "repair":
        result = cmd_repair(username)
    elif cmd == "verses":
        result = cmd_verses(username)
    elif cmd == "study":
        result = cmd_study(username, arg)
    elif cmd == "skilltree":
        result = cmd_skilltree(username, arg)
    elif cmd == "party":
        result = cmd_party(username, arg)
    elif cmd == "who":
        result = cmd_who()
    elif cmd == "help":
        result = cmd_help()
    else:
        return f"Unknown command: {cmd}. Type 'help' for commands."

    # tick command-based buffs
    buff_msgs = tick_player_buffs(username)
    if buff_msgs:
        result = result + "\n" + "\n".join(buff_msgs)
    # hostile counter-attack
    db = db_conn()
    prow = get_player(db, username)
    loc = prow[1]
    counter_msgs = hostile_counter_attack(username, db, loc)
    db.close()
    if counter_msgs:
        result = result + "\n" + "\n".join(counter_msgs)
    return result

def handle_client(sock, addr):
    try:
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    except Exception as e:
        print(f"[ERROR] TCP_NODELAY failed: {e}")
    print(f"[THREAD] handle_client started for {addr}", flush=True)
    username = authenticate(sock, addr)
    if not username:
        sock.close()
        return

    with clients_lock:
        if username in clients:
            send_to(sock, "This account is already logged in. Disconnecting.")
            sock.close()
            return
        clients[username] = sock

    db = db_conn()
    row = get_player(db, username)
    loc = row[1]
    dname = display_name(db, username)
    db.close()
    broadcast_to_location(loc, f">> {dname} has come online.", exclude=username)
    send_to(sock, cmd_look(username))
    send_to(sock, "\nType 'help' for commands.")

    try:
        while True:
            data = recv_line(sock)
            if data is None:
                break
            response = handle_command(username, data)
            if data.strip().lower() == "quit":
                send_to(sock, "Goodbye!")
                break
            if response:
                send_to(sock, response)
    except Exception as e:
        print(f"[ERROR] {username} game loop: {e}", flush=True)
    finally:
        _sock_buffers.pop(sock, None)
        with clients_lock:
            clients.pop(username, None)
        party = player_parties.pop(username, None)
        if party:
            party.discard(username)
            if len(party) == 1:
                last = next(iter(party))
                player_parties.pop(last, None)
                with clients_lock:
                    if last in clients:
                        send_to(clients[last], f">> Party disbanded ({username} went offline).")
        db = db_conn()
        row = db.execute("SELECT location FROM players WHERE username=?", (username,)).fetchone()
        db.close()
        if row:
            db2 = db_conn()
            broadcast_to_location(row[0], f">> {display_name(db2, username)} has gone offline.")
            db2.close()
        sock.close()
        print(f"[{username} disconnected]", flush=True)

def server():
    init_db()
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", PORT))
    s.listen(5)
    s.settimeout(1.0)
    local_ip = socket.gethostbyname(socket.gethostname())

    print(f"MMO Server running on {local_ip}:{PORT}")
    print("Waiting for players...")
    try:
        while True:
            try:
                conn, addr = s.accept()
            except socket.timeout:
                continue
            print(f"[Connection from {addr}]")
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("\nServer shutting down.")
        s.close()

# ── Client ──

def client(addr):
    import msvcrt
    host, port = addr, PORT
    if ":" in addr:
        parts = addr.replace("tcp://", "").split(":")
        host, port = parts[0], int(parts[1])

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((host, int(port)))
    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    print("Connected to server.\n")

    running = True
    input_buffer = []
    buf_lock = threading.Lock()
    cmd_history = []
    history_idx = [-1]
    macros = {}  # key -> command string
    macro_dir = os.path.dirname(os.path.abspath(__file__))
    client_username = [None]  # captured during auth
    auth_step = [0]  # 0=choice, 1=username, 2=password, 3=done

    def save_macros():
        if client_username[0] and macros:
            with open(os.path.join(macro_dir, f"macros_{client_username[0]}.json"), "w") as f:
                json.dump(macros, f)
        elif client_username[0]:
            p = os.path.join(macro_dir, f"macros_{client_username[0]}.json")
            if os.path.exists(p):
                os.remove(p)

    def load_macros(uname):
        p = os.path.join(macro_dir, f"macros_{uname}.json")
        if os.path.exists(p):
            try:
                with open(p) as f:
                    macros.update(json.load(f))
            except Exception:
                pass

    def clear_and_print(text):
        with buf_lock:
            sys.stdout.write("\r\033[K")
            sys.stdout.write(text)
            if not text.endswith("\n"):
                sys.stdout.write("\n")
            sys.stdout.write("> " + "".join(input_buffer))
            sys.stdout.flush()

    def recv_loop():
        nonlocal running
        while running:
            try:
                data = sock.recv(4096)
                if not data:
                    clear_and_print("[Disconnected from server]")
                    running = False
                    break
                clear_and_print(data.decode())
            except Exception as e:
                if running:
                    clear_and_print(f"[Connection lost: {e}]")
                    running = False
                break

    threading.Thread(target=recv_loop, daemon=True).start()

    def redraw_input():
        sys.stdout.write("\r\033[K> " + "".join(input_buffer))
        sys.stdout.flush()

    sys.stdout.write("> ")
    sys.stdout.flush()
    while running:
        if not msvcrt.kbhit():
            time.sleep(0.02)
            continue
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):
            key = msvcrt.getwch()
            # Alt+key macros (alt sends \x00 prefix on Windows)
            with buf_lock:
                # F-key macros
                fkey_map = {";": "f1", "<": "f2", "=": "f3", ">": "f4", "?": "f5", "@": "f6", "A": "f7", "B": "f8", "C": "f9", "D": "f10", "\x85": "f11", "\x86": "f12"}
                fk = fkey_map.get(key)
                if fk and fk in macros:
                    mcmd = macros[fk]
                    sys.stdout.write("\r\033[K" + mcmd + "\n")
                    sys.stdout.flush()
                    input_buffer.clear()
                    sock.sendall((mcmd + "\n").encode())
                    sys.stdout.write("> ")
                    sys.stdout.flush()
                    continue
                if key == "H":  # up arrow
                    if cmd_history and history_idx[0] < len(cmd_history) - 1:
                        history_idx[0] += 1
                        input_buffer.clear()
                        input_buffer.extend(cmd_history[-(history_idx[0] + 1)])
                        redraw_input()
                elif key == "P":  # down arrow
                    if history_idx[0] > 0:
                        history_idx[0] -= 1
                        input_buffer.clear()
                        input_buffer.extend(cmd_history[-(history_idx[0] + 1)])
                        redraw_input()
                    elif history_idx[0] == 0:
                        history_idx[0] = -1
                        input_buffer.clear()
                        redraw_input()
            continue
        if ch == "\r":
            with buf_lock:
                msg = "".join(input_buffer)
                input_buffer.clear()
                sys.stdout.write("\r\033[K" + msg + "\n")
                sys.stdout.flush()
            if msg.strip():
                cmd_history.append(list(msg))
                # handle macro commands locally
                stripped = msg.strip()
                if stripped.lower() == "macros":
                    history_idx[0] = -1
                    if not macros:
                        with buf_lock:
                            sys.stdout.write("No macros set.\n> ")
                            sys.stdout.flush()
                        continue
                    with buf_lock:
                        sys.stdout.write("Macros:\n")
                        for k, v in sorted(macros.items()):
                            sys.stdout.write(f"  {k} -> {v}\n")
                        sys.stdout.write("> ")
                        sys.stdout.flush()
                    continue
                if stripped.lower().startswith("macro "):
                    parts = stripped.split(None, 2)
                    if len(parts) == 2:
                        mkey = parts[1]
                        macros.pop(mkey, None)
                        save_macros()
                        history_idx[0] = -1
                        with buf_lock:
                            sys.stdout.write(f"Macro {mkey} removed.\n> ")
                            sys.stdout.flush()
                        continue
                    elif len(parts) >= 3:
                        mkey, mcmd = parts[1], parts[2]
                        macros[mkey] = mcmd
                        save_macros()
                        history_idx[0] = -1
                        with buf_lock:
                            sys.stdout.write(f"Macro set: {mkey} -> {mcmd}\n> ")
                            sys.stdout.flush()
                        continue
            history_idx[0] = -1
            if not running:
                break
            sock.sendall((msg + "\n").encode())
            if auth_step[0] < 3:
                if auth_step[0] == 1:
                    client_username[0] = msg.strip()
                    load_macros(client_username[0])
                auth_step[0] += 1
            if msg.strip().lower() == "quit":
                running = False
                break
            with buf_lock:
                sys.stdout.write("> ")
                sys.stdout.flush()
        elif ch == "\x08":
            with buf_lock:
                if input_buffer:
                    input_buffer.pop()
                    sys.stdout.write("\b \b")
                    sys.stdout.flush()
        elif ch == "\x03":
            break
        else:
            with buf_lock:
                input_buffer.append(ch)
                sys.stdout.write(ch)
                sys.stdout.flush()

    sock.close()

# ── Main ──

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Server:  python mmo.py server")
        print("  Client:  python mmo.py client <address>")
        sys.exit(1)

    mode = sys.argv[1].lower()
    if mode == "server":
        server()
    elif mode == "client":
        if len(sys.argv) < 3:
            print("Usage: python mmo.py client <ip_or_address>")
            sys.exit(1)
        client(sys.argv[2])
